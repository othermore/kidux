"""Updates from the panel, by keyboard: looked for, found, installed (plan step 9.8).

The package it updates is made in the machine and served from a directory
(`kidux-as canary`); the real archive is never touched. Its update
re-executes systemd half-way, as an update of systemd does, and the panel
says it is installed all the same (D124). Then the System
page's Advanced settings (D52): Chromium's options, set from the command
line before the panel opened, shown on their page, and saved again from it.

Then Debian's daily upgrade fenced as the panel's install is (D115), with
a stand-in for it that only leaves a mark and waits, so that nothing needs
to be there to install: under Leo's session it is skipped; when Leo logs
out the daemon starts it; and Leo, signing in while it runs, waits on the
sign-in screen and gets in once it has finished.

Last, the computer is not turned off in the middle of an installation
(D130), with a slow update of the tests' own whose postinst waits:
Restart asked on the sign-in screen while it installs says that the
computer will restart by itself and offers Cancel, and says so still once
the daemon has restarted, as an update of Kidux's own restarts it; the
computer restarts when the update ends, and the package is whole after the
start. Installed
again, a child's own PowerOff is refused while dpkg runs, and a restart
asked of systemd itself, which stops the job's unit, waits for the step it
is on: the package is whole after the start.
"""

import time

from sessionlib import (
    ADULT_PASSWORD,
    CHILD,
    CHILD_PASSWORD,
    REPO,
    Machine,
    active_terminal,
    boot_id,
    child_session,
    copy,
    children_count,
    greeter_log,
    open_panel,
    pointer,
    report,
    root,
    screens_counted,
    shlex_quote,
    up,
    wait,
)

AUDIT = "/home/.kidux/state/audit.log"
DAILY = "apt-daily-upgrade.service"
#: Debian's daily download and upgrade, and the timers that start them.
SERVICES = f"apt-daily.service {DAILY}"
TIMERS = "apt-daily.timer apt-daily-upgrade.timer"
#: The stand-in's drop-in, beside kidux-base's own, and the mark it leaves.
STAND_IN = "/etc/systemd/system/apt-daily-upgrade.service.d/zz-kidux-test.conf"
RAN = "/var/tmp/daily-upgrade.ran"
#: How long the stand-in takes, long enough for Leo to try to sign in.
STAND_IN_SECONDS = 45


#: The tests' slow update (D130): kidux-test-slow, its postinst writing a
#: mark and waiting, from a repository of the machine's own.
SLOW_SECONDS = 60
SLOW_MARK = "/var/tmp/slow.mark"
SLOW = r"""set -e
old="$1"; new="$2"; seconds="$3"
base=/var/tmp/slow
dpkg --purge kidux-test-slow >/dev/null 2>&1 || true
rm -rf "$base"; mkdir -p "$base/repo"
for v in "$old" "$new"; do
  t="$base/$v"; mkdir -p "$t/DEBIAN"
  printf 'Package: kidux-test-slow\nVersion: %s\nArchitecture: all\nMaintainer: Kidux tests <tests@kidux.invalid>\nDescription: a slow update the tests install\n' "$v" > "$t/DEBIAN/control"
  if [ "$v" = "$new" ]; then
    printf '#!/bin/sh\nif [ "$1" = configure ]; then\n  echo start >> /var/tmp/slow.mark\n  sleep %s\n  echo end >> /var/tmp/slow.mark\nfi\n' "$seconds" > "$t/DEBIAN/postinst"
    chmod 755 "$t/DEBIAN/postinst"
  fi
  dpkg-deb --root-owner-group --build "$t" "$base/kidux-test-slow_${v}_all.deb" >/dev/null
done
DEBIAN_FRONTEND=noninteractive apt-get install -y -o DPkg::Lock::Timeout=600 "$base/kidux-test-slow_${old}_all.deb" >/dev/null
cp "$base/kidux-test-slow_${new}_all.deb" "$base/repo/"
cd "$base/repo"
deb="kidux-test-slow_${new}_all.deb"
{ dpkg-deb -f "$deb"; printf 'Filename: ./%s\nSize: %s\nSHA256: %s\n\n' "$deb" "$(stat -c %s "$deb")" "$(sha256sum "$deb" | cut -d' ' -f1)"; } > Packages
printf 'Origin: slow\nLabel: slow\nSuite: slow\nCodename: slow\nDate: %s\nSHA256:\n %s %s Packages\n' "$(date -u '+%a, %d %b %Y %H:%M:%S UTC')" "$(sha256sum Packages | cut -d' ' -f1)" "$(stat -c %s Packages)" > Release
echo "deb [trusted=yes] file:$base/repo ./" > /etc/apt/sources.list.d/kidux-test-slow.list
rm -f /var/tmp/slow.mark
"""
#: A client of the daemon's, as the panel is: unlocks and asks for the updates.
APPLY = """#!/usr/bin/python3
import sys
from gi.repository import Gio, GLib
bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
def call(method, interface, signature, arguments, answer=None):
    return bus.call_sync("org.kidux.Daemon1", "/org/kidux/Daemon1",
                         "org.kidux.Daemon1." + interface, method,
                         GLib.Variant(signature, arguments), GLib.VariantType(answer)
                         if answer else None, 0, 30000, None)
token = call("Unlock", "Parental1", "(s)", (sys.argv[1],), "(s)").unpack()[0]
call("ApplyUpdates", "System1", "(s)", (token,))
"""
APPLY_PATH = "/usr/local/lib/kidux-tests/apply-updates.py"


def slow_update(old: str, new: str) -> bool:
    """`old` installed, `new` waiting with its slow postinst, and the job asked."""
    made = root(f"sh -c {shlex_quote(SLOW)} slow {old} {new} {SLOW_SECONDS}", timeout=600)
    script = REPO / "build" / "vm" / "apply-updates.py"
    script.write_text(APPLY)
    copy(script, APPLY_PATH)
    script.unlink()
    asked = root(f"runuser -u debian -- python3 {APPLY_PATH} {shlex_quote(ADULT_PASSWORD)}")
    return made.returncode == 0 and asked.returncode == 0 and wait(
        lambda: "start" in root(f"cat {SLOW_MARK} 2>/dev/null").stdout, 240, 1)


def slow_installed(version: str) -> bool:
    """The slow package at `version`, configured, and nothing of dpkg's half done."""
    return (root("dpkg-query -W -f='${db:Status-Abbrev} ${Version}' kidux-test-slow"
                 ).stdout.strip() == f"ii  {version}"
            and root("dpkg --audit").stdout.strip() == ""
            and "end" in root(f"cat {SLOW_MARK}").stdout)


def power_state() -> str:
    """The daemon's System1.PowerState, as busctl says it: `sb "reboot" true`."""
    return root("busctl call org.kidux.Daemon1 /org/kidux/Daemon1 org.kidux.Daemon1.System1 "
                "PowerState 2>&1").stdout.strip()


def restarted(before: str, seconds: int = 300) -> bool:
    return wait(lambda: up() and boot_id() not in ("", before), seconds, 3)


def held_restart(machine: Machine) -> None:
    """Restart on the sign-in screen while the slow update installs (D130)."""
    report("the tests' slow update installs from the panel's job", slow_update("1.0", "1.1"),
           root(f"tail -3 {AUDIT}").stdout)
    before = boot_id()
    asked = machine.mark()
    machine.monitor("system_powerdown")
    machine.shown("power", asked, 15)
    machine.key("tab")                           # from Cancel to Restart
    held = machine.mark()
    machine.key("ret")
    shown = machine.shown("power_held", held, 15)
    # The pointer in the corner, off the picture the guide shows.
    pointer("1,1")
    machine.still(2)
    machine.screenshot("power-held")
    report("Restart, asked while it installs, is held: the screen says the computer will "
           "restart by itself, and offers Cancel",
           shown and audit_line("reboot held", "ok") and boot_id() == before,
           greeter_log() + root(f"tail -3 {AUDIT}").stdout)
    gone = ("turning_off", "choose", "waiting")
    kept = screens_counted(gone)
    root("systemctl restart kidux-daemon")
    back = wait(lambda: "true" in power_state(), 30, 0.5)
    time.sleep(5)                                # the screen asks once a second
    state = power_state()
    report("the daemon restarted meanwhile, as an update of Kidux's own restarts it: the "
           "screen still says so, and the restart is still held",
           back and screens_counted(gone) == kept and state == 'sb "reboot" true'
           and boot_id() == before, state + "\n" + greeter_log())
    report("and the computer restarts by itself when the update ends",
           restarted(before, SLOW_SECONDS + 300), root(f"tail -3 {AUDIT}").stdout)
    report("with the package whole after the start", slow_installed("1.1"),
           root("dpkg --audit; dpkg-query -W kidux-test-slow").stdout)


def stopped_job(machine: Machine) -> None:
    """The panel's job is not cut (D130, T3)."""
    report("installed again", slow_update("1.1", "1.2"), root(f"tail -3 {AUDIT}").stdout)
    uid = root(f"id -u {CHILD}").stdout.strip()
    refused = root(f"runuser -u {CHILD} -- env XDG_RUNTIME_DIR=/run/user/{uid} busctl call "
                   "org.freedesktop.login1 /org/freedesktop/login1 "
                   "org.freedesktop.login1.Manager PowerOff b false 2>&1")
    report("a child's own PowerOff is refused while dpkg runs",
           refused.returncode != 0 and "denied" in refused.stdout.lower(), refused.stdout)
    before = boot_id()
    root("systemctl start --no-block reboot.target")
    report("a restart asked of systemd itself waits for the step the job is on",
           restarted(before, SLOW_SECONDS + 300), root("journalctl -b -1 -u kidux-update "
                                                       "-o cat --no-pager | tail -5").stdout)
    report("and the package is whole after the start", slow_installed("1.2"),
           root("dpkg --audit; dpkg-query -W kidux-test-slow; "
                f"cat {SLOW_MARK}").stdout)
    root("dpkg --purge kidux-test-slow; rm -rf /var/tmp/slow "
         "/etc/apt/sources.list.d/kidux-test-slow.list")


def audit_line(action: str, outcome: str) -> bool:
    lines = root(f"grep '\"action\": \"{action}\"' {AUDIT}").stdout.splitlines()
    return any(f'"outcome": "{outcome}"' in line for line in lines)


def daily(field: str) -> str:
    return root(f"systemctl show -p {field} --value {DAILY}").stdout.strip()


def runs() -> int:
    return len(root(f"cat {RAN} 2>/dev/null").stdout.split())


def sign_in(machine: Machine) -> None:
    """Leo, the first picture, and Leo's password."""
    password = machine.mark()
    machine.key("ret")
    machine.shown("password", password)
    machine.submit(CHILD_PASSWORD)


def log_out(machine: Machine) -> bool:
    """Leo logs out from the lock screen, past Continue and Adult."""
    locked = machine.mark()
    machine.monitor("system_powerdown")
    wait(lambda: active_terminal() == "tty8", 20)
    machine.shown("locked", locked)
    machine.key("tab")
    machine.key("tab")
    asked = machine.mark()
    machine.key("ret")
    machine.shown("child_password", asked)
    choose = machine.submit(CHILD_PASSWORD)
    gone = wait(lambda: child_session() is None, 30)
    machine.shown("choose", choose, 30)
    return gone


def daily_upgrade(machine: Machine) -> None:
    # Debian's own timers are held still meanwhile, and a run of theirs is
    # waited for: a machine started a day after its image was made has a
    # missed daily upgrade to make up within its first hour, and one that
    # began here would run the stand-in and keep Leo out when the test does
    # not expect it. The only runs are then the test's own start and the
    # daemon's.
    root(f"systemctl stop {TIMERS}")
    wait(lambda: not any(state in ("active", "activating", "deactivating")
                         for state in root(f"systemctl is-active {SERVICES}").stdout.split()),
         600, 2)
    unit = ("[Service]\nExecStartPre=\nExecStart=\n"
            f"ExecStart=/bin/sh -c 'echo ran >> {RAN}; sleep {STAND_IN_SECONDS}'\n")
    root(f"rm -f {RAN} && mkdir -p {STAND_IN.rsplit('/', 1)[0]} "
         f"&& printf '%s' \"{unit}\" > {STAND_IN} && systemctl daemon-reload")
    report("Debian's daily upgrade has kidux-base's condition, beside the test's stand-in",
           "kidux-no-child-session" in daily("ExecCondition")
           and root(f"systemctl cat {DAILY}").stdout.count("zz-kidux-test.conf") == 1,
           root(f"systemctl cat {DAILY}").stdout)

    sign_in(machine)
    signed_in = wait(lambda: child_session() is not None, 30)
    root(f"systemctl start {DAILY}", timeout=120)
    report("with Leo signed in, it is skipped, and nothing of it runs",
           signed_in and daily("Result") == "exec-condition" and runs() == 0,
           daily("Result") + "\n" + root(f"journalctl -b -u {DAILY} --no-pager | tail -5").stdout)

    report("when Leo logs out, the daemon starts it",
           log_out(machine) and wait(lambda: runs() == 1, 30)
           and audit_line("daily upgrade", "started"),
           root(f"journalctl -b -u {DAILY} --no-pager | tail -5").stdout
           + root(f"tail -3 {AUDIT}").stdout)

    # While it runs, Leo's password gets the waiting screen, which goes back
    # to the pictures by itself; once it has finished, Leo gets in.
    waiting = machine.mark()
    sign_in(machine)
    held = (machine.shown("waiting", waiting, 15) and child_session() is None
            and daily("ActiveState") in ("active", "activating"))
    finished = wait(lambda: daily("ActiveState") == "inactive", STAND_IN_SECONDS + 30, 2)
    choose = machine.mark()
    machine.shown("choose", choose, 30)
    sign_in(machine)
    report("Leo, signing in while it runs, waits, and gets in once it has finished",
           held and finished and wait(lambda: child_session() is not None, 30),
           greeter_log())
    report("and the run Leo waited for was the only one", runs() == 1,
           root(f"cat {RAN}").stdout)
    log_out(machine)

    root(f"rm -f {STAND_IN} {RAN} && systemctl daemon-reload && systemctl start {TIMERS}")


def suspending(machine: Machine) -> None:
    """The System page's Suspending the computer (D119): the lid's setting
    suspends; Nothing chosen for the lid is saved at once."""
    open_panel(machine)
    machine.still()
    for _ in range(5 + children_count() + 3):
        machine.key("shift-tab")
    before = machine.mark()
    machine.key("ret")
    machine.shown("panel_system", before, 10)
    # From the current password, as for Advanced, and one more.
    for _ in range(11):
        machine.key("tab")
    before = machine.mark()
    machine.key("ret")
    shown = machine.shown("panel_power", before, 10)
    machine.screenshot("panel-system-power")
    config = "/home/.kidux/config.toml"
    report("Suspending the computer is beside Advanced", shown, greeter_log())

    # The lid's list has the focus: its last choice, Nothing.
    machine.key("ret")
    machine.still(2)
    machine.key("end")
    before = machine.mark()
    machine.key("ret")
    machine.shown("panel_power", before, 10)
    report("choosing Nothing for the lid saves it at once",
           wait(lambda: 'lid_action = "nothing"' in root(f"cat {config}").stdout, 10),
           root(f"grep lid_action {config}").stdout + root(f"tail -2 {AUDIT}").stdout)
    root("runuser -u debian -- /usr/local/bin/kidux-as set-config lid_action "
         "'\"sleep\"'")
    before = machine.mark()
    machine.key("esc")                           # the panel closes
    machine.shown("choose", before)


def run(machine: Machine) -> None:
    made = root("/usr/local/bin/kidux-as canary")
    report("a package to update waits in a local repository", made.returncode == 0,
           made.stdout + made.stderr)
    root("runuser -u debian -- /usr/local/bin/kidux-as set-config chromium_flags "
         "'[\"--disable-gpu-compositing\"]'")

    report("the adult panel opens from the sign-in screen", open_panel(machine), greeter_log())
    machine.still()
    # From the first child's name: back past the five controls that give
    # time, every child, Add and Network, to System.
    children = children_count()
    for _ in range(5 + children + 3):
        machine.key("shift-tab")
    before = machine.mark()
    machine.key("ret")
    report("the system page", machine.shown("panel_system", before, 10), greeter_log())
    machine.screenshot("panel-updates-none")

    # From the current password, back past Show, to Look for updates.
    machine.key("shift-tab")
    machine.key("shift-tab")
    machine.key("ret")
    found = wait(lambda: audit_line("update check", "ok"), 180, 2)
    time.sleep(2)                                # the page asks the daemon once a second
    machine.screenshot("panel-updates-found")
    report("looking for updates from the panel finds the one there is", found,
           root(f"tail -3 {AUDIT}").stdout)

    machine.key("shift-tab")
    machine.key("shift-tab")
    machine.key("ret")                           # Install
    time.sleep(2)
    machine.screenshot("panel-updates-progress")
    finished = wait(lambda: audit_line("update finished", "ok"), 300, 2)
    time.sleep(2)                                # the page asks the daemon once a second
    machine.screenshot("panel-updates-done")
    version = root("dpkg-query -W -f='${Version}' kidux-test-canary").stdout.strip()
    report("and installing it from the panel puts it in place", finished and version == "1.1",
           version + "\n" + root(f"tail -3 {AUDIT}").stdout)

    # The page drawn again has the focus on the current password: past the
    # new one twice, Save, language, keyboard, scale, and the two minutes and
    # Set of a computer left alone, to the button under Advanced.
    for _ in range(10):
        machine.key("tab")
    before = machine.mark()
    machine.key("ret")
    shown = machine.shown("panel_advanced", before, 10)
    machine.screenshot("panel-system-advanced")
    report("Advanced, on the System page, shows the pointer's steps and Chromium's options "
           "for this machine",
           shown and root("cat /etc/kidux/chromium-flags").stdout == "--disable-gpu-compositing\n",
           greeter_log())
    saves = int(root(f"grep -c '\"action\": \"config set\"' {AUDIT}").stdout.strip() or 0)
    # From the pointer's speed, past the scroll's, the statistics switch and
    # the options, to Save.
    for _ in range(4):
        machine.key("tab")
    before = machine.mark()
    machine.key("ret")
    machine.shown("panel_advanced", before, 10)
    report("and Save there keeps them, in the file Chromium's starter reads",
           wait(lambda: int(root(f"grep -c '\"action\": \"config set\"' {AUDIT}").stdout.strip()
                            or 0) > saves, 10)
           and root("stat -c '%U %a' /etc/kidux/chromium-flags").stdout.strip() == "root 644"
           and root("cat /etc/kidux/chromium-flags").stdout == "--disable-gpu-compositing\n",
           root(f"tail -2 {AUDIT}").stdout)
    root("runuser -u debian -- /usr/local/bin/kidux-as set-config chromium_flags '[]'")

    # The page drawn again has the focus on the pointer's speed: on to the
    # touchpad's scroll, whose list opens with no step chosen until a key
    # moves in it; Home is its first, Much slower.
    machine.key("tab")
    machine.key("ret")
    machine.still(2)
    machine.key("home")
    before = machine.mark()
    machine.key("ret")
    machine.shown("panel_advanced", before, 10)
    machine.screenshot("panel-system-advanced-scroll")
    report("choosing Much slower for two fingers writes it where a child's session reads it",
           wait(lambda: "<scrollFactor>0.25</scrollFactor>"
                in root("cat /etc/kidux/input.xml").stdout, 10)
           and root("stat -c '%U %a' /etc/kidux/input.xml").stdout.strip() == "root 644",
           root("cat /etc/kidux/input.xml").stdout + root(f"tail -2 {AUDIT}").stdout)
    root("runuser -u debian -- /usr/local/bin/kidux-as set-config scroll_speed 0")

    before = machine.mark()
    machine.key("esc")                           # the panel closes
    machine.shown("choose", before)
    root("rm -f /etc/apt/sources.list.d/kidux-test-canary.list")
    machine.still()

    suspending(machine)
    daily_upgrade(machine)
    held_restart(machine)
    stopped_job(machine)
