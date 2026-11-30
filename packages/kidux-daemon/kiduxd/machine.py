"""systemd and logind, as the lock needs them (the real `locker.Machine`)."""

import subprocess
import time
from pathlib import Path

from gi.repository import Gio, GLib

from kidux import paths

from . import drives
from .errors import Busy, Failed
from .locker import LOCK_VT
from .tools import CONSOLE_VT, FILES, UNITS
from .updates import (DAILY, RUNNING, SCRIPT, STATUS, STOP_SECONDS, UNIT, UNIT_GONE,
                      UNIT_RUNNING, UNIT_UNKNOWN)

SYSTEMD = "org.freedesktop.systemd1"
SYSTEMD_PATH = "/org/freedesktop/systemd1"
SYSTEMD_MANAGER = "org.freedesktop.systemd1.Manager"

LOGIND = "org.freedesktop.login1"
LOGIND_PATH = "/org/freedesktop/login1"
LOGIND_MANAGER = "org.freedesktop.login1.Manager"
SESSION = "org.freedesktop.login1.Session"
SEAT = "org.freedesktop.login1.Seat"
SEAT0 = "/org/freedesktop/login1/seat/seat0"

TIMEOUT_MS = 10_000
#: How long the question about an update's unit waits for systemd: it is
#: asked from the daemon's main loop, which answers the lock, the time and
#: the sign-in, every half second while a job runs, and a job systemd does
#: not answer about is asked about again (D124). A call in flight while
#: systemd re-executes itself fails with NoReply after some 0.4 seconds,
#: and the next one is answered (update-watch-plan.md, section 1). The
#: daily upgrade's questions, asked once at a sign-in or a log-out, wait
#: TIMEOUT_MS: their true answer is worth the wait.
WATCH_TIMEOUT_MS = 1_000
#: The one answer that says a unit is gone, as against not answering.
NO_SUCH_UNIT = "org.freedesktop.systemd1.NoSuchUnit"
#: How long a drive is given to be written out and unmounted, a little more
#: than its unit's own TimeoutStartSec, and how often it is asked about.
TAKE_OUT_SECONDS = 150
TAKE_OUT_POLL_SECONDS = 0.1


def locker_unit(username: str) -> str:
    return f"kidux-locker@{username}.service"


class SystemMachine:
    def __init__(self, connection: Gio.DBusConnection) -> None:
        self._connection = connection

    def _call(self, name, path, interface, method, arguments=None, reply=None,
              timeout_ms=TIMEOUT_MS):
        """The call's answer, or Failed with `remote`, the name of the D-Bus
        error that came back over the bus, from the other side or from the
        bus itself (NoReply when the other side left without answering);
        empty when no error came back over the bus: the call's own timeout,
        the bus gone."""
        try:
            result = self._connection.call_sync(
                name,
                path,
                interface,
                method,
                arguments,
                GLib.VariantType(reply) if reply else None,
                Gio.DBusCallFlags.NONE,
                timeout_ms,
                None,
            )
        except GLib.Error as error:
            failed = Failed(f"{method} failed: {error.message}")
            failed.remote = Gio.DBusError.get_remote_error(error) or ""
            raise failed from error
        return result.unpack() if result is not None else None

    def _session_property(self, session_path: str, name: str):
        value = self._call(
            LOGIND,
            session_path,
            "org.freedesktop.DBus.Properties",
            "Get",
            GLib.Variant("(ss)", (SESSION, name)),
            "(v)",
        )
        return value[0]

    # --- the lock screen's unit ------------------------------------------------

    def start_locker(self, username: str) -> None:
        self._call(
            SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "StartUnit",
            GLib.Variant("(ss)", (locker_unit(username), "replace")), "(o)",
        )

    def stop_locker(self, username: str) -> None:
        self._call(
            SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "StopUnit",
            GLib.Variant("(ss)", (locker_unit(username), "replace")), "(o)",
        )

    def locker_ready(self) -> bool:
        """True once logind shows a greeter-class session on the lock screen's terminal."""
        sessions = self._call(LOGIND, LOGIND_PATH, LOGIND_MANAGER, "ListSessions",
                              None, "(a(susso))")[0]
        for _id, _uid, _user, _seat, path in sessions:
            try:
                if (
                    self._session_property(path, "Class") == "greeter"
                    and self._session_property(path, "VTNr") == LOCK_VT
                ):
                    return True
            except Failed:
                continue
        return False

    # --- the seat and the session ----------------------------------------------

    def switch_to(self, vt: int) -> None:
        self._call(LOGIND, SEAT0, SEAT, "SwitchTo", GLib.Variant("(u)", (vt,)))

    def session_active(self, session_path: str) -> bool:
        return bool(self._session_property(session_path, "Active"))

    def terminate(self, session_path: str) -> None:
        self._call(LOGIND, session_path, SESSION, "Terminate")

    def stop_scope(self, scope: str) -> None:
        self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "StopUnit",
                   GLib.Variant("(ss)", (scope, "replace")), "(o)")

    def wake_input(self) -> None:
        """A change event on every input device, so that a compositor that
        has just resumed reads its device queue now rather than on the
        child's first key (locker.py, `unlock`)."""
        subprocess.run(["udevadm", "trigger", "--subsystem-match=input", "--action=change"],
                       check=True, timeout=10, capture_output=True)

    def session_closing(self, session_path: str) -> bool:
        """Whether logind is ending this session: its leader has gone, and
        what is left of it is still running. False for one that is gone."""
        try:
            return self._session_property(session_path, "State") == "closing"
        except Failed:
            return False

    # --- freezing --------------------------------------------------------------

    def freeze(self, scope: str) -> None:
        self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "FreezeUnit",
                   GLib.Variant("(s)", (scope,)))

    def thaw(self, scope: str) -> None:
        self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "ThawUnit",
                   GLib.Variant("(s)", (scope,)))

    # --- updates (daemon.md section 13) ----------------------------------------

    def start_update(self, kind: str, package: str = "") -> None:
        """Run `kidux-update <kind> [package]` in a transient unit of its own.

        Outside the daemon's walls, which keep it off the network and the
        system read-only, and outside its cgroup, so that an update that
        restarts the daemon does not take the job down with it. The fixed
        name is what makes two jobs at once impossible.
        """
        properties = [
            ("Description", GLib.Variant("s", "Kidux update")),
            ("ExecStart", GLib.Variant("a(sasb)", [(SCRIPT, [SCRIPT, kind]
                                                    + ([package] if package else []), False)])),
            ("Environment", GLib.Variant("as", [f"KIDUX_UPDATE_STATUS={STATUS}"])),
            ("CollectMode", GLib.Variant("s", "inactive-or-failed")),
            # A stop waits for the step running, as Debian's daily upgrade's
            # does: SIGTERM to the script alone, which lets apt and dpkg end,
            # and only after fifteen minutes the rest (D130).
            ("KillMode", GLib.Variant("s", "mixed")),
            ("TimeoutStopUSec", GLib.Variant("t", STOP_SECONDS * 1_000_000)),
        ]
        try:
            self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "StartTransientUnit",
                       GLib.Variant("(ssa(sv)a(sa(sv)))", (UNIT, "fail", properties, [])), "(o)")
        except Failed as error:
            if "exists" in str(error) or "already" in str(error):
                raise Busy("an update is already running") from error
            raise

    # --- the adult's tools (tools.py) -------------------------------------------

    def start_tool(self, tool: str, arguments: list[str]) -> None:
        """Start an adult's tool: the files, a transient unit as root in a
        mount namespace of its own, which /usr/libexec/kidux-files sets up
        before it runs the file manager as the trusted screens' user. Its
        walls leave a command typed into the file manager's *Open with* no
        more than the file manager itself can do: the system read-only but
        for the drives and the homes the view shows, no network, no system
        bus, no other process to see or signal, and in the trusted screens'
        user's runtime directory the display's socket and nothing else, so
        that neither their session bus nor their systemd can be asked to
        start a program outside the walls. `arguments` are kidux-files':
        the display, the machine's language, the children."""
        if tool != FILES:
            self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "StartUnit",
                       GLib.Variant("(ss)", (UNITS[tool], "fail")), "(o)")
            return
        import pwd

        from . import files

        runtime = f"/run/user/{pwd.getpwnam(paths.GREETER_USER).pw_uid}"
        display = f"{runtime}/{arguments[0]}"
        program = "/usr/libexec/kidux-files"
        properties = [
            ("Description", GLib.Variant("s", "Kidux: the adult's files")),
            ("ExecStart", GLib.Variant("a(sasb)", [(program, [program, *arguments], False)])),
            ("PrivateMounts", GLib.Variant("b", True)),
            ("PrivateTmp", GLib.Variant("b", True)),
            ("PrivateNetwork", GLib.Variant("b", True)),
            ("PrivatePIDs", GLib.Variant("s", "yes")),
            ("ProtectSystem", GLib.Variant("s", "strict")),
            # /home for the view's binds, under a tmpfs once they are made;
            # /media is not bound here, which would list each drive twice:
            # kidux-files gives the drives already mounted their writing back.
            ("ReadWritePaths", GLib.Variant("as", ["/home"])),
            ("InaccessiblePaths", GLib.Variant("as", ["/run/dbus/system_bus_socket"])),
            ("TemporaryFileSystem", GLib.Variant("a(ss)", [(runtime, "mode=0755")])),
            ("BindReadOnlyPaths", GLib.Variant("a(ssbt)", [(display, display, False, 0)])),
            # The view, under /run by the name a person reads (files.py).
            ("RuntimeDirectory", GLib.Variant("as", [files.view_name(arguments[1])])),
            ("CollectMode", GLib.Variant("s", "inactive-or-failed")),
        ]
        try:
            self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "StartTransientUnit",
                       GLib.Variant("(ssa(sv)a(sa(sv)))", (UNITS[tool], "fail", properties, [])),
                       "(o)")
        except Failed as error:
            if "exists" in str(error) or "already" in str(error):
                raise Busy("the files are open already") from error
            raise

    def active_vt(self) -> int:
        """The terminal in front, from the kernel; 0 when it cannot be read."""
        try:
            with open("/sys/class/tty/tty0/active") as active:
                return int(active.read().strip().removeprefix("tty"))
        except (OSError, ValueError):
            return 0

    def to_console(self) -> None:
        """The console's terminal in front, through logind, as the lock's."""
        self.switch_to(CONSOLE_VT)

    def back_from_console(self, vt: int) -> None:
        """The terminal that was in front before the console, and its input
        devices woken, as after a lock (section 10): a compositor given the
        screen back otherwise loses the first key."""
        self.switch_to(vt or 7)
        import time
        time.sleep(0.5)
        self.wake_input()

    def stop_tool(self, tool: str) -> None:
        self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "StopUnit",
                   GLib.Variant("(ss)", (UNITS[tool], "replace")), "(o)")

    def tool_running(self, tool: str) -> bool | None:
        """Whether the tool's unit runs; None when systemd does not answer."""
        try:
            path = self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "GetUnit",
                              GLib.Variant("(s)", (UNITS[tool],)), "(o)", WATCH_TIMEOUT_MS)[0]
            state = self._unit_property(path, "Unit", "ActiveState", WATCH_TIMEOUT_MS)
        except Failed as error:
            return False if getattr(error, "remote", "") == NO_SUCH_UNIT else None
        return state in RUNNING

    # --- the drives (drives.py, D129) ---------------------------------------------

    def take_out_drive(self, device: str) -> int | None:
        """Run `kidux-drive-out@<device>.service` and wait for it: the
        status of `kidux-drive take-out`, or None when it did not run to
        its end. Asked from a thread of its own (service.Later). systemd
        unloads an inactive unit as soon as nothing refers to it, and its
        status with it, so the unit is referred to (Unit.Ref) from before
        it starts until its status is read."""
        unit = drives.UNIT.format(device=device)
        path = self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "LoadUnit",
                          GLib.Variant("(s)", (unit,)), "(o)")[0]
        self._call(SYSTEMD, path, "org.freedesktop.systemd1.Unit", "Ref")
        try:
            before = self._unit_property(path, "Service", "ExecMainExitTimestampMonotonic")
            self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "StartUnit",
                       GLib.Variant("(ss)", (unit, "replace")), "(o)")
            deadline = time.monotonic() + TAKE_OUT_SECONDS
            while self._unit_property(path, "Unit", "Job")[0] != 0:
                if time.monotonic() > deadline:
                    raise Failed(f"{unit} did not end")
                time.sleep(TAKE_OUT_POLL_SECONDS)
            ended = self._unit_property(path, "Service", "ExecMainExitTimestampMonotonic")
            result = self._unit_property(path, "Service", "Result")
            status = self._unit_property(path, "Service", "ExecMainStatus")
        finally:
            try:
                self._call(SYSTEMD, path, "org.freedesktop.systemd1.Unit", "Unref")
            except Failed:
                pass
        return int(status) if result == "success" and ended > before else None

    def modules_offered(self) -> tuple[str, str]:
        """What apt's lists and dpkg say about the module packages, for
        catalogue.available: read only, from the lists as they are."""
        search = subprocess.run(["apt-cache", "search", "--names-only", "--full",
                                 "^kidux-module-"],
                                capture_output=True, text=True, timeout=60)
        installed = subprocess.run(["dpkg-query", "-W", "-f",
                                    "${Package} ${Version} ${db:Status-Status}\n",
                                    "kidux-module-*"],
                                   capture_output=True, text=True, timeout=60)
        return search.stdout, installed.stdout

    def dpkg_half_done(self) -> bool:
        """Whether dpkg has work left half done, as a cut in the middle of
        an installation leaves it: its journal of updates not yet merged,
        or a package `dpkg --audit` names (D131). Read only."""
        try:
            if any(Path("/var/lib/dpkg/updates").iterdir()):
                return True
        except OSError:
            pass
        done = subprocess.run(["dpkg", "--audit"], capture_output=True, text=True, timeout=60)
        return bool(done.stdout.strip())

    def kidux_packages(self) -> str:
        """What dpkg says about every Kidux package, for the versions the
        screens show: one "package version status" a line."""
        done = subprocess.run(["dpkg-query", "-W", "-f",
                               "${Package} ${Version} ${db:Status-Status}\n",
                               "kidux-*", "python3-kidux"],
                              capture_output=True, text=True, timeout=60)
        return done.stdout

    def _unit_property(self, path: str, interface: str, name: str,
                       timeout_ms: int = TIMEOUT_MS):
        return self._call(SYSTEMD, path, "org.freedesktop.DBus.Properties", "Get",
                          GLib.Variant("(ss)", (f"org.freedesktop.systemd1.{interface}", name)),
                          "(v)", timeout_ms)[0]

    def update_unit(self) -> str:
        """What systemd says of the update's unit: UNIT_RUNNING, UNIT_GONE
        when it has no such unit or the unit has stopped, or UNIT_UNKNOWN
        when it does not answer (D124)."""
        try:
            path = self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "GetUnit",
                              GLib.Variant("(s)", (UNIT,)), "(o)", WATCH_TIMEOUT_MS)[0]
            state = self._unit_property(path, "Unit", "ActiveState", WATCH_TIMEOUT_MS)
        except Failed as error:
            return UNIT_GONE if getattr(error, "remote", "") == NO_SUCH_UNIT else UNIT_UNKNOWN
        return UNIT_RUNNING if state in RUNNING else UNIT_GONE

    def daily_upgrade_state(self) -> tuple[str, str] | None:
        """Debian's daily upgrade's state and its last run's result, `exec-condition`
        for one its condition skipped; empty where systemd has no such unit;
        None when systemd does not answer within TIMEOUT_MS, which a child's
        sign-in takes as an upgrade that may be running (D124)."""
        try:
            path = self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "LoadUnit",
                              GLib.Variant("(s)", (DAILY,)), "(o)")[0]
            if self._unit_property(path, "Unit", "LoadState") != "loaded":
                return ("", "")
            return (self._unit_property(path, "Unit", "ActiveState"),
                    self._unit_property(path, "Service", "Result"))
        except Failed:
            return None

    def start_daily_upgrade(self) -> None:
        self._call(SYSTEMD, SYSTEMD_PATH, SYSTEMD_MANAGER, "StartUnit",
                   GLib.Variant("(ss)", (DAILY, "replace")), "(o)")
