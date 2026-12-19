"""The adult's files (D127; files-plan.md, F4 and F5).

A USB stick with a saved game on it is plugged in. The adult opens the
panel, its Files page says the stick is connected, and *Open the files*
opens the file manager over the panel, in its unit, as the trusted
screens' user with no capability, in a namespace of its own where /home
holds nothing and the children's folders are a view in which they are its
own: a file it makes in Leo's folder is Leo's on the disk, and one it
copies from Leo's to Marta's is Marta's; the view is a folder named
*Children* in the machine's language, which the window's title says. Its
walls leave it no network, no system bus, a process namespace of its own,
and in the trusted screens' user's runtime directory the display's socket
alone: not their session bus, not their systemd. With the keyboard the adult
copies the saved game from the stick into Nora's folder, where it is
Nora's. Closed, the file manager ends its unit, and the panel is back on
its Files page. Left alone for the panel's minute, the file manager and
the panel close. Opened by a client of the daemon's, as the panel does,
it closes when that client leaves the bus. On the Files page, *Take out*
beside the stick, with the keyboard, says it is in use while a program
holds a file of it, which stays, and then takes it out (D129).
"""

import subprocess
import time
from pathlib import Path

from sessionlib import (
    ADULT_PASSWORD,
    CHILD,
    REPO,
    RUN,
    VM,
    Machine,
    children_count,
    copy,
    greeter_log,
    open_panel,
    report,
    root,
    shlex_quote,
    wait,
)

GAME = "a saved game of Kydux\n"
MKFS_VFAT = "/usr/sbin/mkfs.vfat"
AS = "runuser -u debian -- /usr/local/bin/kidux-as"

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
#: A program that holds a file of the stick open.
HOLDER = "kidux-tests-holder"
#: The view's folder, by the machine's language.
CHILDREN = {"es": "Niños", "en": "Children", "fr": "Enfants"}


def stick() -> Path:
    """A FAT stick of 32 MB labelled KIDUX with the saved game on it."""
    path = VM / f"{RUN}-drive-files.img"
    path.unlink(missing_ok=True)
    subprocess.run(["truncate", "-s", "32M", str(path)], check=True)
    subprocess.run([MKFS_VFAT, "-n", "KIDUX", str(path)], check=True, capture_output=True)
    game = VM / f"{RUN}-partida.txt"
    game.write_text(GAME)
    subprocess.run(["mcopy", "-i", str(path), str(game), "::partida.txt"], check=True)
    game.unlink()
    return path


def running() -> bool:
    return root("systemctl is-active kidux-files").stdout.strip() == "active"


def thunar() -> str:
    """The file manager's process, its pid as the machine sees it."""
    return root("pgrep -x thunar | head -1").stdout.strip()


def inside(command: str) -> str:
    """A command in the file manager's namespaces, as the trusted screens' user."""
    return root(f"nsenter -t {thunar()} -m -n -p --setuid $(id -u _greetd) "
                f"--setgid $(id -g _greetd) sh -c {shlex_quote(command)} 2>&1").stdout


def to_the_files_page(machine: Machine) -> bool:
    """From the first child's name: back past the five controls that give
    time, every child, Add, Network and System, to Files."""
    machine.still()
    for _ in range(5 + children_count() + 4):
        machine.key("shift-tab")
    before = machine.mark()
    machine.key("ret")
    return machine.shown("panel_files", before, 10)


def open_the_files(machine: Machine) -> bool:
    """*Open the files*, which has the focus: the file manager comes up."""
    before = machine.mark()
    machine.key("ret")
    opened = (machine.shown("panel_files_open", before, 10)
              and wait(lambda: running() and thunar() != "", 30, 0.5))
    time.sleep(2)
    machine.still()
    return opened


def taken_out(outcome: str) -> int:
    """How many times the audit trail says a drive was taken out, with
    `outcome`."""
    return int(root("grep -c '\"action\": \"drive taken out\".*\"outcome\": "
                    f"\"{outcome}\"' /home/.kidux/state/audit.log || true").stdout.strip() or 0)


def language() -> str:
    """The machine's language, as the panel has it: `es_ES.UTF-8`."""
    return root(f"{AS} get-config default_language").stdout.strip().strip('"')


def client_said(text: str) -> bool:
    return text in root(f"journalctl -u {UNIT} -o cat --no-pager").stdout


def run(machine: Machine) -> None:
    image = stick()
    said = machine.plug(image, "files")
    report("a stick is plugged in", not said and wait(
        lambda: root("findmnt /media/KIDUX").returncode == 0, 10, 0.5), said)
    root(f"rm -f /home/{CHILD}/from-the-adult.txt /home/marta/from-the-adult.txt "
         "/home/nora/partida.txt")

    report("the adult opens the panel", open_panel(machine), greeter_log())
    report("its Files page", to_the_files_page(machine), greeter_log())
    machine.screenshot("panel-files")
    report("Open the files opens the file manager over the panel", open_the_files(machine),
           root("journalctl -u kidux-files -o cat --no-pager | grep -v -E "
                "'GFileInfo|gfileinfo' | tail -15").stdout + greeter_log())
    machine.screenshot("adult-files")

    pid = thunar()
    status = root(f"grep -E '^(Uid|CapEff|CapBnd|NoNewPrivs)' /proc/{pid}/status").stdout
    report("the file manager is the trusted screens' user's, with no capability",
           pid != "" and "Uid:\t" + root("id -u _greetd").stdout.strip() in status
           and "CapEff:\t0000000000000000" in status and "CapBnd:\t0000000000000000" in status
           and "NoNewPrivs:\t1" in status, status)
    name = root("systemctl show -P RuntimeDirectory kidux-files").stdout.strip()
    view = f"/run/{name}"
    folders = inside(f"ls '{view}'").splitlines()
    report("its view, a folder named Children in the machine's language, holds a folder for "
           "each child, by name, which the file manager's title says",
           name == CHILDREN[language()[:2]] and folders == ["Leo", "Marta", "Nora"],
           f"{name}: {folders}")
    inside(f"echo from the adult > '{view}/Leo/from-the-adult.txt' && "
           f"cp '{view}/Leo/from-the-adult.txt' '{view}/Marta/'")
    owners = root(f"stat -c %U /home/{CHILD}/from-the-adult.txt /home/marta/from-the-adult.txt"
                  ).stdout.split()
    report("a file it makes in Leo's folder is Leo's, and its copy in Marta's is Marta's",
           owners == [CHILD, "marta"], owners)
    hidden = inside("ls -A /home; ls /home/.kidux /home/debian 2>&1 | head -2")
    report("/home holds nothing in its namespace: not the family's state, not the "
           "administrator's home",
           "No such file" in hidden and "debian" not in hidden.splitlines()[0:1], hidden)
    walls = inside("cat /proc/net/dev | tail -n +3 | cut -d: -f1 | tr -d ' '; "
                   "test -r /run/dbus/system_bus_socket && echo bus; "
                   "ls /proc | grep -c '^[0-9]'; touch /etc/kidux-tests 2>&1; "
                   "echo x > /media/KIDUX/kidux-tests && echo drive-writable; "
                   "rm -f /media/KIDUX/kidux-tests")
    lines = walls.splitlines()
    report("and no network, no system bus, few processes to see, a system it cannot write, "
           "and the stick it can", lines[:1] == ["lo"] and "bus" not in lines
           and int(lines[1]) < 20 and "Read-only" in walls and "drive-writable" in walls, walls)
    settings = inside("cat /tmp/home/.config/xfce4/xfconf/xfce-perchannel-xml/thunar.xml")
    report("the stick is hidden from its Devices, whose eject cannot work, the drives' "
           "bookmark being the way to it",
           '<property name="hidden-devices" type="array">' in settings
           and '<value type="string" value="KIDUX"/>' in settings, settings)
    uid = root("id -u _greetd").stdout.strip()
    runtime = inside(f"ls -A /run/user/{uid}").split()
    first = inside("cat /proc/1/comm").strip()
    report("in its runtime directory the display's socket alone, no session bus and no "
           "systemd, and its processes in a namespace of their own",
           runtime == ["wayland-0"] and first not in ("", "systemd")
           and inside("readlink /proc/self/ns/pid") != root("readlink /proc/1/ns/pid").stdout,
           f"{runtime} {first} " + root(f"ls -A /run/user/{uid}").stdout)

    # With the keyboard: to the side pane, its last place, the bookmark of
    # the drives, which opens /media in the list (the stick itself is hidden
    # from Devices); out to the toolbar and back to the list, its first
    # folder, the stick, opened; every file on it copied; back to the side
    # pane, and down from its top past Places to Leo, Marta and Nora;
    # pasted there.
    for key in ("shift-tab", "end", "ret"):
        machine.key(key)
    time.sleep(1)
    for key in ("tab", "shift-tab", "home", "ret"):
        machine.key(key)
    time.sleep(1)
    for key in ("ctrl-a", "ctrl-c", "shift-tab", "home", "down", "down", "down", "ret"):
        machine.key(key)
    time.sleep(1)
    machine.key("ctrl-v")
    report("the adult copies the saved game from the stick into Nora's folder with the "
           "keyboard, and it is Nora's",
           wait(lambda: root("stat -c %U /home/nora/partida.txt").stdout.strip() == "nora"
                and root("cat /home/nora/partida.txt").stdout == GAME, 15),
           root("ls -la /home/nora").stdout)

    back = machine.mark()
    machine.key("ctrl-q")
    report("closed, the file manager ends its unit, and the panel is back on its Files page",
           wait(lambda: not running(), 15) and machine.shown("panel_files", back, 15),
           greeter_log())

    # Left alone for the panel's minute: the screen takes the minutes when
    # it starts.
    root(f"{AS} set-config idle_lock_minutes 1")
    choose = machine.mark()
    root("systemctl restart greetd")
    machine.shown("choose", choose, 60)
    report("with the panel's minutes at one, the files open again", open_panel(machine)
           and to_the_files_page(machine) and open_the_files(machine), greeter_log())
    left = machine.mark()
    report("left alone, the file manager and the panel close",
           wait(lambda: not running(), 120, 2) and machine.shown("choose", left, 30),
           root("journalctl -b -o cat -t kidux-idle | tail -5").stdout + greeter_log())
    root(f"{AS} set-config idle_lock_minutes 5")
    choose = machine.mark()
    root("systemctl restart greetd")
    machine.shown("choose", choose, 60)

    script = REPO / "build" / "vm" / "open-files.py"
    script.write_text(CLIENT)
    copy(script, CLIENT_PATH)
    script.unlink()
    root(f"systemctl stop {UNIT} 2>/dev/null; systemctl reset-failed {UNIT} 2>/dev/null")
    root(f"systemd-run --quiet --uid=debian --unit={UNIT} python3 {CLIENT_PATH} "
         f"{shlex_quote(ADULT_PASSWORD)}")
    report("opened by a client of the daemon's, as the panel does",
           wait(lambda: client_said("opened") and running(), 30, 0.5))
    root(f"systemctl stop {UNIT}")
    report("they close when the client leaves the bus", wait(lambda: not running(), 15))

    # Take out, beside the stick on the Files page: from Open the files,
    # which has the focus, back to the last row's button.
    root(f"systemctl stop {HOLDER} 2>/dev/null; systemctl reset-failed {HOLDER} 2>/dev/null")
    root(f"systemd-run --quiet --unit={HOLDER} sh -c 'exec sleep 300 < /media/KIDUX/partida.txt'")
    report("the adult opens the panel's Files page again", open_panel(machine)
           and to_the_files_page(machine), greeter_log())
    busy = taken_out("busy")
    again = machine.mark()
    machine.key("shift-tab")
    machine.key("ret")
    report("Take out beside a stick a program holds a file of says it is in use, and the stick "
           "stays", wait(lambda: taken_out("busy") > busy, 20)
           and machine.shown("panel_files", again, 10)
           and root("findmnt /media/KIDUX").returncode == 0, greeter_log())
    machine.screenshot("panel-files-in-use")
    root(f"systemctl stop {HOLDER}")
    done = taken_out("ok")
    again = machine.mark()
    machine.key("shift-tab")
    machine.key("ret")
    report("let go, Take out takes it out", wait(lambda: taken_out("ok") > done, 20)
           and machine.shown("panel_files", again, 10)
           and root("findmnt /media/KIDUX").returncode != 0, greeter_log())
    machine.key("esc")

    machine.unplug("files")
    image.unlink(missing_ok=True)
    root(f"rm -f /home/{CHILD}/from-the-adult.txt /home/marta/from-the-adult.txt "
         "/home/nora/partida.txt")
