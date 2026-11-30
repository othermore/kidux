"""A text login for the administrator, from the panel (D128; files-plan.md, F6).

The Advanced page's Open, at its end, opens a login prompt on terminal 9 and
locks the panel. At the prompt no key leads to another terminal: Alt+F7,
Alt+F8, Alt+Left and Ctrl+Alt+F7 change nothing. The administrator logs in
with the keyboard, and exit brings the sign-in screen back, which takes
keys. A prompt left alone is gone after two minutes, and the sign-in
screen is back. Ctrl+Alt+Escape at the prompt brings the trusted screen
back too. From the lock screen, with Leo's session locked, the panel opens
the console the same way, and Leo's session is still locked and frozen
after it.
"""

import time

from sessionlib import (
    CHILD,
    CHILD_PASSWORD,
    Machine,
    active_terminal,
    child_session,
    children_count,
    greeter_log,
    lock_screen_adult,
    open_panel,
    report,
    root,
    shlex_quote,
    wait,
)

#: The administrator's password, which the cloud image leaves unset.
ADMIN_PASSWORD = "admin words"


def console_log() -> str:
    return root("journalctl -b -o cat -u kidux-console --no-pager | tail -8; "
                "tail -3 /home/.kidux/state/audit.log").stdout


def to_the_console(machine: Machine) -> bool:
    """From the panel's first page: back to System, on to Advanced, and on
    from the pointer's speed past the scroll's, the statistics switch, the
    options and Save to the text console's Open, which opens it."""
    machine.still()
    for _ in range(5 + children_count() + 3):
        machine.key("shift-tab")
    before = machine.mark()
    machine.key("ret")
    machine.shown("panel_system", before, 10)
    # From the current password, past the new one twice, Save, language,
    # keyboard, scale, and the two minutes and Set, to Advanced.
    for _ in range(10):
        machine.key("tab")
    before = machine.mark()
    machine.key("ret")
    machine.shown("panel_advanced", before, 10)
    for _ in range(5):
        machine.key("tab")
    machine.key("ret")
    return wait(lambda: active_terminal() == "tty9", 15, 0.5) and wait(
        lambda: root("systemctl is-active kidux-console").stdout.strip() == "active", 10, 0.5)


def console_gone(terminal: str, seconds: float = 20) -> bool:
    return (wait(lambda: root("systemctl is-active kidux-console").stdout.strip() != "active",
                 seconds, 0.5)
            and wait(lambda: active_terminal() == terminal, 10, 0.5))


def run(machine: Machine) -> None:
    root(f"echo {shlex_quote('debian:' + ADMIN_PASSWORD)} | chpasswd")

    report("the adult opens the panel", open_panel(machine), greeter_log())
    report("and Open, at the end of the Advanced page, opens a login prompt on terminal 9",
           to_the_console(machine), console_log() + greeter_log())
    time.sleep(1)
    machine.screenshot("console")
    report("and locks the panel",
           '"reason": "console opened"' in root("grep '\"panel locked\"' "
                                                "/home/.kidux/state/audit.log | tail -1").stdout)
    for keys in ("alt-f7", "alt-f8", "alt-left", "ctrl-alt-f7"):
        machine.key(keys)
        time.sleep(1)
    report("at the prompt, Alt+F7, Alt+F8, Alt+Left and Ctrl+Alt+F7 lead nowhere",
           active_terminal() == "tty9", active_terminal())

    machine.type("debian\n")
    time.sleep(2)
    machine.type(ADMIN_PASSWORD + "\n")
    report("the administrator logs in with the keyboard",
           wait(lambda: "tty9" in root("loginctl list-sessions --no-legend | grep debian"
                                       ).stdout, 15), root("loginctl list-sessions").stdout)
    machine.screenshot("console-logged-in")
    machine.type("exit\n")
    report("exit ends the console, and the sign-in screen is back", console_gone("tty7"),
           console_log())
    time.sleep(1)
    password = machine.mark()
    machine.key("ret")                           # Leo, the first picture
    took = machine.shown("password", password, 10)
    back = machine.mark()
    machine.key("esc")
    machine.shown("choose", back)
    report("and it takes keys", took, greeter_log())
    report("the console's keys are given back to the text terminals",
           "Console_7" in root("dumpkeys | grep -c Console_7 >/dev/null && "
                               "dumpkeys | grep -m1 -o Console_7").stdout, console_log())

    report("opened again", open_panel(machine) and to_the_console(machine), console_log())
    report("a prompt left alone is gone after two minutes, and the sign-in screen is back",
           console_gone("tty7", 150), console_log())

    report("opened again", open_panel(machine) and to_the_console(machine), console_log())
    asked = machine.mark()
    machine.key("ctrl-alt-esc")
    report("Ctrl+Alt+Escape at the prompt brings the trusted screen back, which asks what "
           "the power button asks", console_gone("tty7") and machine.shown("power", asked, 15),
           console_log() + greeter_log())
    back = machine.mark()
    machine.key("ret")                           # Cancel has the focus
    machine.shown("choose", back, 10)

    # Leo signs in and is locked; from the lock screen, the panel, and the
    # console from it.
    password = machine.mark()
    machine.key("ret")
    machine.shown("password", password)
    machine.submit(CHILD_PASSWORD)
    wait(lambda: child_session() is not None, 30)
    time.sleep(3)
    locked = machine.mark()
    machine.monitor("system_powerdown")
    wait(lambda: active_terminal() == "tty8", 20)
    machine.shown("locked", locked)
    lock_screen_adult(machine)
    # 15, 30, 60 minutes, the adult's own number and its button, save, log
    # out, then the panel.
    for _ in range(7):
        machine.key("tab")
    before = machine.mark()
    machine.key("ret")
    machine.shown("panel_children", before)
    report("from the lock screen, with Leo's session locked, the panel opens the console",
           to_the_console(machine), console_log())
    machine.key("ctrl-alt-esc")
    uid = root(f"id -u {CHILD}").stdout.strip()
    frozen = f"systemctl show user@{uid}.service -p FreezerState --value"
    report("and back from it, the lock screen is there and Leo's session still locked and "
           "frozen", console_gone("tty8") and root(frozen).stdout.strip() == "frozen"
           and child_session() is not None, console_log() + root(frozen).stdout)

    # Leo logs out from the lock screen.
    machine.still()
    for key in ("esc", "esc"):
        machine.key(key)
        time.sleep(1)
    machine.key("tab")
    machine.key("tab")
    asked = machine.mark()
    machine.key("ret")
    machine.shown("child_password", asked)
    choose = machine.submit(CHILD_PASSWORD)
    report("Leo logs out", wait(lambda: child_session() is None, 30)
           and machine.shown("choose", choose, 30), greeter_log())
    root("passwd -l debian >/dev/null")
