"""A drive that mounts itself, for everyone, and the child is told
(D126; files-plan.md, F2 and F3).

USB sticks, made here as images and plugged into the machine's USB
controller through QEMU's monitor. With nobody signed in, a FAT stick with
a saved game on it is at /media/<its label> within ten seconds, mounted so
that nothing on it runs and every file is everyone's. Leo signs in, and a
bubble says the stick is connected and where its files are. Plugged in
while he is signed in, an ext4 stick with no label is /media/USB, a
program on it does not run, and a second stick with the first one's label
is /media/<label> 2, each with its bubble. Leo reads the saved game and
writes a file of his own; the reference web module's Save window lists the
stick by its name, and a page asked for a file on the stick is refused.
His file is on the stick when it is pulled out, unmounted by nobody, and
every directory goes with its stick. The web module is installed through
the daemon at the start and removed at the end.
"""

import subprocess
import time
from pathlib import Path

from sessionlib import (
    CHILD,
    CHILD_PASSWORD,
    VM,
    RUN,
    Machine,
    active_terminal,
    as_child,
    child_session,
    greeter_log,
    journal_count,
    launcher_log,
    launcher_shown,
    pointer,
    report,
    root,
    shlex_quote,
    wait,
    windows,
)

#: What the saved game says, and what Leo writes.
GAME = "a saved game of Kydux\n"
LEOS = "written by Leo\n"
#: The development machine's own tools, which make the images without root.
MKFS_VFAT, MKFS_EXT4 = "/usr/sbin/mkfs.vfat", "/usr/sbin/mkfs.ext4"


def image(name: str) -> Path:
    path = VM / f"{RUN}-drive-{name}.img"
    path.unlink(missing_ok=True)
    return path


def fat(name: str, label: str, files: dict) -> Path:
    """A FAT stick of 64 MB, the whole of it one filesystem, with `files`."""
    path = image(name)
    subprocess.run(["truncate", "-s", "64M", str(path)], check=True)
    subprocess.run([MKFS_VFAT, "-n", label, str(path)], check=True, capture_output=True)
    for file_name, text in files.items():
        source = VM / f"{RUN}-drive-{file_name}"
        source.write_text(text)
        subprocess.run(["mcopy", "-i", str(path), str(source), f"::{file_name}"], check=True)
        source.unlink()
    return path


def ext4(name: str, files: dict) -> Path:
    """An ext4 stick of 16 MB with no label, with `files` as (text, mode)."""
    path = image(name)
    folder = VM / f"{RUN}-drive-{name}.d"
    subprocess.run(["rm", "-rf", str(folder)], check=True)
    folder.mkdir()
    for file_name, (text, mode) in files.items():
        (folder / file_name).write_text(text)
        (folder / file_name).chmod(mode)
    subprocess.run(["truncate", "-s", "16M", str(path)], check=True)
    subprocess.run([MKFS_EXT4, "-q", "-d", str(folder), str(path)], check=True)
    subprocess.run(["rm", "-rf", str(folder)], check=True)
    return path


def read_back(path: Path, file_name: str) -> str:
    """A file on a FAT image, read on this machine once it is pulled out."""
    done = subprocess.run(["mtype", "-i", str(path), f"::{file_name}"], capture_output=True,
                          text=True)
    return done.stdout if done.returncode == 0 else ""


def options(directory: str) -> set[str]:
    """The options a directory is mounted with, empty when it is not."""
    found = root(f"findmnt -n -o OPTIONS --mountpoint {shlex_quote(directory)}").stdout.strip()
    return set(found.split(",")) if found else set()


def gone(directory: str) -> bool:
    return root(f"test -e {shlex_quote(directory)}").returncode != 0


def drive_log() -> str:
    return root("journalctl -b --no-pager -o cat -t kidux-drive | tail -12").stdout


def sign_in(machine: Machine) -> bool:
    password = machine.mark()
    machine.key("ret")                           # Leo, the first picture
    machine.shown("password", password)
    machine.submit(CHILD_PASSWORD)
    return wait(lambda: child_session() is not None, 30) and launcher_shown(machine)


def log_out(machine: Machine) -> bool:
    """The power button, then Log out on the lock screen, and Leo's password."""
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
    ended = wait(lambda: child_session() is None, 30)
    machine.shown("choose", choose, 30)
    return ended


def hello_web(command: str) -> bool:
    """`kidux-as install|remove hello-web`: the daemon's job, start to end."""
    return root(f"runuser -u debian -- /usr/local/bin/kidux-as {command} hello-web",
                timeout=1500).stdout.startswith(command + ("ed " if command == "install" else "d "))


def told(name: str) -> int:
    """How many times this boot the launcher has said that a drive is connected."""
    return journal_count("kidux-launcher", f"drives: {name} is connected")


def dialog() -> dict:
    """Chromium's file window: a window of Chromium's own, of no module."""
    return next((w for w in windows() if w.get("app_id") == "chromium"), {})


def page_title() -> str:
    return next((w.get("title") or "" for w in windows() if w.get("module") == "hello-web"), "")


def run(machine: Machine) -> None:
    game = fat("game", "KIDUX", {"partida.txt": GAME})
    plain = ext4("plain", {"run-me": ("#!/bin/sh\necho ran\n", 0o755)})
    twin = fat("twin", "KIDUX", {})

    report("the reference web module installs through the daemon", hello_web("install"),
           root("tail -5 /var/log/apt/term.log").stdout)
    root(f"runuser -u debian -- /usr/local/bin/kidux-as enable {CHILD} hello-web on")
    report("nobody is signed in", child_session() is None)
    said = machine.plug(game, "game")
    report("a FAT stick plugged in is mounted by itself at /media/KIDUX within ten seconds",
           not said and wait(lambda: options("/media/KIDUX") != set(), 10, 0.5),
           said + drive_log())
    found = options("/media/KIDUX")
    report("so that nothing on it runs, every file is everyone's, and a file is on it once "
           "it is closed",
           {"nosuid", "nodev", "noexec", "fmask=0111", "dmask=0000", "flush"} <= found,
           sorted(found))

    before = told("KIDUX")
    expired = journal_count("kidux-launcher", "closed (1)")
    report("Leo signs in", sign_in(machine), greeter_log() + launcher_log())
    report("and a bubble says the stick is connected, and where its files are",
           wait(lambda: told("KIDUX") > before, 15), launcher_log())
    machine.screenshot("drive-connected")

    before = (told("USB"), told("KIDUX 2"))
    said = machine.plug(plain, "plain")
    report("an ext4 stick with no label is /media/USB",
           not said and wait(lambda: "noexec" in options("/media/USB"), 10, 0.5),
           said + drive_log())
    said = machine.plug(twin, "twin")
    report("a second stick with the first one's label is /media/KIDUX 2",
           not said and wait(lambda: options("/media/KIDUX 2") != set(), 10, 0.5),
           said + drive_log())
    report("each plugged in while Leo is signed in has its bubble",
           wait(lambda: told("USB") > before[0] and told("KIDUX 2") > before[1], 15),
           launcher_log())
    ran = as_child("/media/USB/run-me")
    report("a program on a stick does not run, even one marked to",
           ran.returncode != 0 and "ran" not in ran.stdout
           and root("stat -c %a /media/USB/run-me").stdout.strip() == "755",
           ran.stdout + ran.stderr)
    report("Leo reads the saved game on the stick",
           as_child("cat /media/KIDUX/partida.txt").stdout == GAME)
    wrote = as_child(f"sh -c 'echo {LEOS.strip()} > /media/KIDUX/de-leo.txt'")
    report("and writes a file of his own there", wrote.returncode == 0, wrote.stderr)

    uid = root(f"id -u {CHILD}").stdout.strip()
    asked = root(f"runuser -u {CHILD} -- env XDG_RUNTIME_DIR=/run/user/{uid} timeout 90 chromium "
                 "--headless=new --user-data-dir=/tmp/kidux-tests-headless "
                 "--dump-dom file:///media/KIDUX/partida.txt", timeout=120)
    root("rm -rf /tmp/kidux-tests-headless")
    report("a page asked for a file on the stick is refused by Chromium's policy",
           "ERR_BLOCKED_BY_ADMINISTRATOR" in asked.stderr and GAME.strip() not in asked.stdout,
           asked.stdout[-300:] + asked.stderr[-600:])

    # The file manager is the adult's (D127): a folder asked for in Leo's
    # session, as a module's Show in folder does, opens nothing but a bubble.
    session = (f"env XDG_CONFIG_DIRS=/usr/share/kidux/session/xdg:/etc/xdg "
               f"XDG_DATA_DIRS=/usr/share/kidux/session/share:/usr/local/share:/usr/share "
               f"XDG_CURRENT_DESKTOP=kidux WAYLAND_DISPLAY=wayland-0 "
               f"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{uid}/bus")
    bubbles = journal_count("kidux-launcher", "from Kidux")
    as_child(f"{session} timeout 30 xdg-open /home/{CHILD}")
    report("a folder opened from Leo's session opens no file manager, only a bubble",
           wait(lambda: journal_count("kidux-launcher", "from Kidux") > bubbles, 15)
           and root(f"pgrep -u {CHILD} -x thunar").stdout.strip() == "", launcher_log())
    as_child(f"{session} timeout 40 busctl --user call org.freedesktop.FileManager1 "
             f"/org/freedesktop/FileManager1 org.freedesktop.FileManager1 ShowFolders "
             f"ass 1 file:///home/{CHILD} ''")
    report("nor does asking the session's bus for one, as Chromium's Show in folder does",
           root(f"pgrep -u {CHILD} -x thunar").stdout.strip() == "")

    # The bubbles pass after their eight seconds, so that the picture of
    # the Save window shows the window; the pointer, left anywhere by the
    # tests before, goes where it shows nothing.
    wait(lambda: journal_count("kidux-launcher", "closed (1)") >= expired + 4, 30)
    pointer("0.6,0.5")
    # From Lock, which has the focus after the bubbles, back to the tile.
    machine.key("shift-tab")
    machine.key("ret")
    report("Leo opens the reference web module",
           wait(lambda: page_title() != "", 90, 2) and machine.still(10), str(windows()))
    machine.key("shift-tab")                     # Save is the stop before Done
    machine.key("ret")
    opened = wait(lambda: dialog() != {}, 30, 1)
    machine.still(3)
    machine.screenshot("drive-save-window")
    report("its Save window opens, for the guide's picture of the stick in its side pane",
           opened, str(windows()))
    machine.key("esc")
    wait(lambda: dialog() == {}, 10)
    machine.key("alt-f4")
    report("Leo logs out", log_out(machine))

    time.sleep(1)
    for name in ("game", "plain", "twin"):
        said = machine.unplug(name)
        if said:
            report(f"the {name} stick is pulled out", False, said)
    report("Leo's file is on the stick, pulled out with nothing unmounted first",
           read_back(game, "de-leo.txt") == LEOS, read_back(game, "de-leo.txt"))
    report("and each stick's directory goes with it",
           wait(lambda: all(gone(d) for d in ("/media/KIDUX", "/media/KIDUX 2", "/media/USB")),
                10, 0.5)
           and root("systemctl list-units --no-legend --state=active 'kidux-drive@*'"
                    ).stdout.strip() == "",
           root("ls -A /media").stdout + drive_log())
    for path in (game, plain, twin):
        path.unlink(missing_ok=True)
    root(f"runuser -u debian -- /usr/local/bin/kidux-as enable {CHILD} hello-web off")
    report("the reference web module is removed through the daemon", hello_web("remove"))
