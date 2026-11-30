"""Every door of session.md section 6 is shut, and SSH still works for adults."""

import time

from sessionlib import (
    Machine,
    active_terminal,
    boot_id,
    difference,
    report,
    root,
    ssh,
    up,
)


def run(machine: Machine) -> None:
    machine.key("ctrl-alt-f2")
    time.sleep(2)
    report("Ctrl+Alt+F2 does nothing", active_terminal() == "tty7", active_terminal())
    machine.screenshot("after-ctrl-alt-f2")
    machine.key("ctrl-alt-f9")
    time.sleep(2)
    report("nor does Ctrl+Alt+F9, the administrator's text console's terminal",
           active_terminal() == "tty7"
           and root("systemctl is-active kidux-console").stdout.strip() != "active",
           active_terminal())

    # The sign-in screen is GTK 4's, which opens its inspector on these
    # keys unless told not to; the inspector would be a window of its own.
    before = machine.frame()
    for keys in ("ctrl-shift-i", "ctrl-shift-d"):
        machine.key(keys)
        machine.still(2)
    report("Ctrl+Shift+I and Ctrl+Shift+D open no GTK inspector",
           difference(before, machine.frame()) < 0.01
           and root("python3 -c \"from gi.repository import Gio; print(Gio.Settings.new("
                    "'org.gtk.gtk4.Settings.Debug').get_boolean('enable-inspector-keybinding'))\""
                    ).stdout.strip() == "False")
    machine.screenshot("after-ctrl-shift-i")

    before = boot_id()
    machine.key("alt-sysrq-b")
    time.sleep(10)
    report("Alt+SysRq+B does nothing", up() and boot_id() == before)

    values = root("sysctl -n kernel.sysrq kernel.yama.ptrace_scope").stdout.split()
    report("SysRq is off and one process cannot watch another", values == ["0", "2"], values)

    for name, expected in (("NAutoVTs", "u 0"), ("KillUserProcesses", "b true"),
                           ("HandlePowerKey", 's "ignore"'), ("HandleLidSwitch", 's "ignore"')):
        got = ssh("busctl get-property org.freedesktop.login1 /org/freedesktop/login1 "
                  f"org.freedesktop.login1.Manager {name}").stdout.strip()
        report(f"logind {name} is {expected.split()[-1]}", got == expected, got)

    report("no text login is waiting on terminal 2",
           ssh("systemctl is-active getty@tty2.service").stdout.strip() != "active")
    report("Ctrl+Alt+Delete is masked",
           ssh("systemctl is-enabled ctrl-alt-del.target").stdout.strip() == "masked",
           ssh("systemctl is-enabled ctrl-alt-del.target").stdout)

    # In C, so that the refusal reads the same on a machine set up in Spanish.
    ran = root("LC_ALL=C runuser -u marta -- /usr/bin/thunar --version")
    report("a child cannot run the file manager, which is the adult's (D127)",
           ran.returncode != 0 and "denied" in (ran.stdout + ran.stderr).lower()
           and root("stat -c '%U:%G %a' /usr/bin/thunar").stdout.strip() == "root:_greetd 750",
           ran.stdout + ran.stderr)

    denied = root("sshd -T -C user=marta,host=x,addr=10.0.2.2 | grep -i '^denygroups'").stdout
    report("a child may not log in over SSH", "kidux-children" in denied, denied)
    report("the administrator still can", up())
