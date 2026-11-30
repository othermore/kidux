"""The drives plugged in, as every screen sees them (D126, D129).

kidux-session mounts a USB stick, a USB disk or a card at /media/<its
name> for everyone (docs/dev/session.md, section 7): a drive is a mount
point directly under /media, and its name is the directory's. The
launcher says so in a bubble, and the adult panel's Files page lists them;
both take one out through the daemon, with the words below, and so does
the eject button of a module's file window (kidux-session's `umount`).
"""

from pathlib import Path

from .i18n import N_

#: The drives together: the bar's button, as a screen reader says it, and
#: the adult's files' bookmark of their folder.
DRIVES = N_("USB sticks and cards")
#: Each drive's button, in the bar's list and on the Files page.
TAKE_OUT = N_("Take out")
#: A drive taken out, which may go now.
TAKEN_OUT = N_("You can take «{name}» out now.")
#: A drive a program still holds a file of, which stays: to a child, and on
#: the panel's Files page, where the adult's files are what holds it.
IN_USE = N_("«{name}» is still being used. Close its files in your modules and try again.")
IN_USE_FILES = N_("«{name}» is still being used. Close the files and try again.")
#: A drive the daemon could not take out for any other reason.
NOT_TAKEN_OUT = N_("«{name}» could not be taken out. An adult can look at it.")

#: Where every drive is mounted, each in a directory of its own.
MEDIA = "/media"
MOUNTINFO = Path("/proc/self/mountinfo")


def unescape(field: str) -> str:
    """A path as the mount table writes it, with `\\040` for a space."""
    return (field.replace("\\040", " ").replace("\\011", "\t").replace("\\012", "\n")
            .replace("\\134", "\\"))


def sources(mountinfo: str) -> dict[str, str]:
    """Every drive's name, a mount point directly under /media, and what
    is mounted there: its device, `/dev/sdb1`."""
    found = {}
    for line in mountinfo.splitlines():
        before, _, after = line.partition(" - ")
        fields, rest = before.split(), after.split()
        if len(fields) < 5:
            continue
        parent, _, name = unescape(fields[4]).rpartition("/")
        if parent == MEDIA and name:
            found[name] = unescape(rest[1]) if len(rest) >= 2 else ""
    return found


def mounted(mountinfo: str) -> set[str]:
    """The drives' names: every mount point directly under /media."""
    return set(sources(mountinfo))


def read_mountinfo() -> str:
    try:
        return MOUNTINFO.read_text()
    except OSError:
        return ""


def connected() -> list[str]:
    """The drives plugged in now, by name."""
    return sorted(mounted(read_mountinfo()), key=str.casefold)
