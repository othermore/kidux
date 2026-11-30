"""A drive plugged in, said to the child (D126; launcher.md, section 2).

kidux-session mounts a USB stick, a USB disk or a card at /media/<its
name> for everyone (session.md, section 7). The launcher watches the mount
table with GIO's own monitor, which needs neither gvfs nor udisks, and,
when a drive appears there, and once at the start of a session for every
drive already there, shows a bubble of Kidux's own that passes like a
module's notice: the drive's name, and that it is in every module's *Open*
and *Save* windows under that name. Nothing is shown when a drive goes.

`mounted` and `appeared` are the pure part, over the text of
/proc/self/mountinfo.
"""

import logging
from collections.abc import Callable
from pathlib import Path

log = logging.getLogger("kidux.launcher")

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
        path = unescape(fields[4])
        parent, _, name = path.rpartition("/")
        if parent == MEDIA and name:
            found.add(name)
    return found


def appeared(before: set[str], now: set[str]) -> list[str]:
    """The drives in `now` that were not in `before`, by name."""
    return sorted(now - before)


def read_mountinfo() -> str:
    try:
        return MOUNTINFO.read_text()
    except OSError:
        return ""


class Drives:
    """Tells `tell(name)` of each drive there at the start and of each one
    that appears afterwards."""

    def __init__(self, tell: Callable[[str], None],
                 read: Callable[[], str] = read_mountinfo) -> None:
        self._tell = tell
        self._read = read
        self._known: set[str] = set()
        self._monitor = None

    def start(self, watch: bool = True) -> None:
        self._known = mounted(self._read())
        for name in sorted(self._known):
            self._say(name)
        if watch:
            from gi.repository import Gio

            self._monitor = Gio.UnixMountMonitor.get()
            self._monitor.connect("mounts-changed", lambda _monitor: self.changed())

    def changed(self) -> None:
        now = mounted(self._read())
        for name in appeared(self._known, now):
            self._say(name)
        self._known = now

    def _say(self, name: str) -> None:
        log.info("drives: %s is connected", name)
        try:
            self._tell(name)
        except Exception:  # noqa: BLE001 — a bubble missed is no reason to stop watching
            log.exception("drives: no bubble for %s", name)
