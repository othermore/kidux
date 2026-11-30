"""The drives plugged in, as every screen sees them (D126).

kidux-session mounts a USB stick, a USB disk or a card at /media/<its
name> for everyone (docs/dev/session.md, section 7): a drive is a mount
point directly under /media, and its name is the directory's. The
launcher says so in a bubble, and the adult panel's Files page lists them.
"""

from pathlib import Path

#: Where every drive is mounted, each in a directory of its own.
MEDIA = "/media"
MOUNTINFO = Path("/proc/self/mountinfo")


def unescape(field: str) -> str:
    """A path as the mount table writes it, with `\\040` for a space."""
    return (field.replace("\\040", " ").replace("\\011", "\t").replace("\\012", "\n")
            .replace("\\134", "\\"))


def mounted(mountinfo: str) -> set[str]:
    """The drives' names: every mount point directly under /media."""
    found = set()
    for line in mountinfo.splitlines():
        fields = line.split()
        if len(fields) < 5:
            continue
        parent, _, name = unescape(fields[4]).rpartition("/")
        if parent == MEDIA and name:
            found.add(name)
    return found


def read_mountinfo() -> str:
    try:
        return MOUNTINFO.read_text()
    except OSError:
        return ""


def connected() -> list[str]:
    """The drives plugged in now, by name."""
    return sorted(mounted(read_mountinfo()), key=str.casefold)
