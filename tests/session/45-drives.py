"""A drive that mounts itself, for everyone (D126; files-plan.md, F2).

USB sticks, made here as images and plugged into the machine's USB
controller through QEMU's monitor, with nobody signed in: a FAT stick with
a saved game on it is at /media/<its label> within ten seconds, mounted so
that nothing on it runs and every file is everyone's; an ext4 stick with
no label is /media/USB, and a program on it does not run; a second stick
with the first one's label is /media/<label> 2. Leo, signed in, reads the
saved game and writes a file of his own, which is on the stick when it is
pulled out, unmounted by nobody; and every directory goes with its stick.
"""

import subprocess
import time
from pathlib import Path

from sessionlib import (
    CHILD_PASSWORD,
    VM,
    RUN,
    Machine,
    active_terminal,
    as_child,
    child_session,
    greeter_log,
    launcher_log,
    launcher_shown,
    report,
    root,
    shlex_quote,
    wait,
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


def run(machine: Machine) -> None:
    game = fat("game", "KIDUX", {"partida.txt": GAME})
    plain = ext4("plain", {"run-me": ("#!/bin/sh\necho ran\n", 0o755)})
    twin = fat("twin", "KIDUX", {})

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

    said = machine.plug(plain, "plain")
    report("an ext4 stick with no label is /media/USB",
           not said and wait(lambda: "noexec" in options("/media/USB"), 10, 0.5),
           said + drive_log())
    said = machine.plug(twin, "twin")
    report("a second stick with the first one's label is /media/KIDUX 2",
           not said and wait(lambda: options("/media/KIDUX 2") != set(), 10, 0.5),
           said + drive_log())

    report("Leo signs in", sign_in(machine), greeter_log() + launcher_log())
    ran = as_child("/media/USB/run-me")
    report("a program on a stick does not run, even one marked to",
           ran.returncode != 0 and "ran" not in ran.stdout
           and root("stat -c %a /media/USB/run-me").stdout.strip() == "755",
           ran.stdout + ran.stderr)
    report("Leo reads the saved game on the stick",
           as_child("cat /media/KIDUX/partida.txt").stdout == GAME)
    wrote = as_child(f"sh -c 'echo {LEOS.strip()} > /media/KIDUX/de-leo.txt'")
    report("and writes a file of his own there", wrote.returncode == 0, wrote.stderr)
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
