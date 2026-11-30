"""The adult's files (D127; files-plan.md, F4 and F5).

The administrator, with the adult password, opens the files through the
daemon on one connection, as the panel does (`Tools1.OpenFiles`), on the
sign-in screen's display. The file manager comes up in its unit, as the
trusted screens' user with no capability, in a namespace of its own where
/home holds nothing and the children's folders are a view in which they
are its own: a file it makes in Leo's folder is Leo's on the disk, and one
it copies from Leo's to Marta's is Marta's. Its walls leave it no network,
no system bus and no other process to see. Closed, it ends its unit, and
the daemon says so; and the panel leaving the bus closes it too.
"""

import time

from sessionlib import (
    ADULT_PASSWORD,
    CHILD,
    REPO,
    Machine,
    copy,
    report,
    root,
    shlex_quote,
    wait,
)

#: A client of the daemon's, as the panel is: unlocks and opens the files on
#: one connection, prints what the daemon says, and keeps the connection
#: until it is stopped or the files close.
CLIENT = """#!/usr/bin/python3
import sys
from gi.repository import Gio, GLib
bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
def call(method, interface, signature, arguments, answer=None):
    return bus.call_sync("org.kidux.Daemon1", "/org/kidux/Daemon1",
                         "org.kidux.Daemon1." + interface, method,
                         GLib.Variant(signature, arguments), GLib.VariantType(answer)
                         if answer else None, 0, 30000, None)
loop = GLib.MainLoop()
def closed(*signal):
    print("closed %s %s" % signal[5].unpack(), flush=True)
    loop.quit()
bus.signal_subscribe("org.kidux.Daemon1", "org.kidux.Daemon1.Tools1", "Closed",
                     "/org/kidux/Daemon1", None, 0, closed)
token = call("Unlock", "Parental1", "(s)", (sys.argv[1],), "(s)").unpack()[0]
call("OpenFiles", "Tools1", "(ss)", (token, "wayland-0"))
print("opened", flush=True)
loop.run()
"""
CLIENT_PATH = "/usr/local/lib/kidux-tests/open-files.py"
UNIT = "kidux-tests-open-files"


def open_files() -> bool:
    """The files opened by the client, in a unit of its own as the
    administrator, so that it outlives this test's SSH command."""
    root(f"systemctl stop {UNIT} 2>/dev/null; systemctl reset-failed {UNIT} 2>/dev/null")
    root(f"systemd-run --quiet --uid=debian --unit={UNIT} python3 {CLIENT_PATH} "
         f"{shlex_quote(ADULT_PASSWORD)}")
    return wait(lambda: client_said("opened") and running(), 30, 0.5)


def client_said(text: str) -> bool:
    return text in root(f"journalctl -u {UNIT} -o cat --no-pager").stdout


def running() -> bool:
    return root("systemctl is-active kidux-files").stdout.strip() == "active"


def thunar() -> str:
    """The file manager's process on the machine, its pid as the machine sees it."""
    return root("pgrep -x thunar | head -1").stdout.strip()


def inside(command: str) -> str:
    """A command in the file manager's namespaces, as the trusted screens' user."""
    pid = thunar()
    return root(f"nsenter -t {pid} -m -n -p --setuid $(id -u _greetd) --setgid $(id -g _greetd) "
                f"sh -c {shlex_quote(command)} 2>&1").stdout


def run(machine: Machine) -> None:
    script = REPO / "build" / "vm" / "open-files.py"
    script.write_text(CLIENT)
    copy(script, CLIENT_PATH)
    script.unlink()
    root(f"rm -f /home/{CHILD}/from-the-adult.txt /home/marta/from-the-adult.txt")

    report("the adult's files open through the daemon, with the adult password",
           open_files(), root(f"journalctl -u {UNIT} -u kidux-files -o cat --no-pager | "
                              "grep -v -E 'GFileInfo|gfileinfo' | tail -20").stdout)
    pid = thunar()
    status = root(f"grep -E '^(Uid|CapEff|CapBnd|NoNewPrivs)' /proc/{pid}/status").stdout
    report("the file manager is the trusted screens' user's, with no capability",
           pid != "" and "Uid:\t" + root("id -u _greetd").stdout.strip() in status
           and "CapEff:\t0000000000000000" in status and "CapBnd:\t0000000000000000" in status
           and "NoNewPrivs:\t1" in status, status)

    folders = inside("ls /run/kidux-files").split()
    report("its view holds a folder for each child, by name", folders == ["Leo", "Marta", "Nora"],
           folders)
    inside("echo from the adult > /run/kidux-files/Leo/from-the-adult.txt && "
           "cp /run/kidux-files/Leo/from-the-adult.txt /run/kidux-files/Marta/")
    owners = root(f"stat -c %U /home/{CHILD}/from-the-adult.txt /home/marta/from-the-adult.txt"
                  ).stdout.split()
    report("a file it makes in Leo's folder is Leo's, and its copy in Marta's is Marta's",
           owners == [CHILD, "marta"], owners)
    hidden = inside("ls -A /home; ls /home/.kidux /home/debian 2>&1 | head -2")
    report("/home holds nothing in its namespace: not the family's state, not the "
           "administrator's home", "No such file" in hidden and "debian" not in
           hidden.splitlines()[0:1], hidden)
    walls = inside("cat /proc/net/dev | tail -n +3 | cut -d: -f1 | tr -d ' '; "
                   "test -r /run/dbus/system_bus_socket && echo bus; "
                   "ls /proc | grep -c '^[0-9]'; touch /etc/kidux-tests 2>&1")
    lines = walls.splitlines()
    report("and no network, no system bus, few processes to see and a system it cannot "
           "write", lines[:1] == ["lo"] and "bus" not in lines and int(lines[1]) < 20
           and "Read-only" in walls, walls)
    machine.screenshot("adult-files-open")

    machine.key("ctrl-q")
    report("closed, it ends its unit, and the daemon says so",
           wait(lambda: not running() and client_said("closed files closed"), 15),
           root(f"journalctl -u {UNIT} -o cat --no-pager | tail -3").stdout)

    report("opened again", open_files())
    root(f"systemctl stop {UNIT}")
    report("the panel's connection leaving the bus closes it",
           wait(lambda: not running(), 15))
    time.sleep(1)
    root(f"rm -f /home/{CHILD}/from-the-adult.txt /home/marta/from-the-adult.txt")
