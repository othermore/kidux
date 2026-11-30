"""What the launcher asks kidux-daemon: its own time, its modules, a lock,
and a drive taken out.

What a child may ask for (polkit's `self` action, D27). Signals are
subscribed on the bus name, so they arrive again by themselves after the
daemon restarts.
"""

from collections.abc import Callable

from gi.repository import Gio, GLib

from kidux import client as kidux_client
from kidux import paths
from kidux.client import DaemonError, DaemonUnavailableError

__all__ = ["DaemonError", "DaemonUnavailableError", "SystemDaemon"]


def outcome_of(error_name: str) -> str:
    """*Take out*'s answer, by the D-Bus error it came back with."""
    return "busy" if error_name == f"{paths.BUS_NAME}.Error.Busy" else "failed"


class SystemDaemon:
    def __init__(self, username: str) -> None:
        self._username = username
        self._client = kidux_client.Client()

    def usage(self) -> tuple[int, int]:
        return self._client.usage(self._username)

    def modules(self) -> list[str]:
        """The ids of the modules enabled for this child, in the daemon's order."""
        return [str(entry.get("id")) for entry in self._client.list_modules(self._username)
                if entry.get("enabled")]

    def module_settings(self, module_id: str) -> dict:
        """What an adult set in a module for this child (D90), never a
        secret."""
        return self._client.my_module_settings(module_id)

    def lock(self) -> None:
        self._client.request_lock()

    def lock_for(self, reason: str) -> None:
        """Lock the session for `reason`, `lid` or `idle` (D67)."""
        self._client.request_lock_for(reason)

    def take_out(self, name: str, done: Callable[[str], None]) -> None:
        """Ask for the drive `name` to be taken out, without waiting for it
        (it may take seconds): `done` is told, in the main loop, "done",
        "busy" while a program holds a file of it, or "failed"."""
        def finished(connection, result) -> None:
            try:
                connection.call_finish(result)
            except GLib.Error as error:
                done(outcome_of(Gio.DBusError.get_remote_error(error) or ""))
                return
            done("done")

        try:
            connection = self._client.connection
        except DaemonUnavailableError:
            done("failed")
            return
        connection.call(paths.BUS_NAME, paths.OBJECT_PATH, f"{paths.BUS_NAME}.Drives1",
                        "TakeOut", GLib.Variant("(s)", (name,)), None,
                        Gio.DBusCallFlags.NONE, kidux_client.TAKE_OUT_TIMEOUT_MS, None, finished)

    def subscribe(self, *, warning, changed) -> bool:
        """`warning(seconds_left)` on TimeWarning; `changed()` on anything that
        changes what the launcher shows: a lock, an unlock, the modules."""
        try:
            connection = self._client.connection
        except DaemonUnavailableError:
            return False

        def mine(handler):
            def on_signal(_c, _s, _p, _i, _n, parameters):
                values = parameters.unpack()
                if values and values[0] == self._username:
                    handler(*values[1:])
            return on_signal

        for interface, name, handler in (
            ("Access1", "TimeWarning", lambda seconds: warning(seconds)),
            ("Access1", "Locked", lambda _reason: changed()),
            ("Access1", "Unlocked", lambda: changed()),
            ("Modules1", "ModulesChanged", lambda: changed()),
        ):
            connection.signal_subscribe(
                paths.BUS_NAME, f"{paths.BUS_NAME}.{interface}", name, paths.OBJECT_PATH,
                None, Gio.DBusSignalFlags.NONE, mine(handler))
        return True
