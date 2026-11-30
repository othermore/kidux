"""A drive plugged in, said to the child (D126; launcher.md, section 2).

kidux-session mounts a USB stick, a USB disk or a card at /media/<its
name> for everyone (session.md, section 7). The launcher watches the mount
table with GIO's own monitor, which needs neither gvfs nor udisks, and,
when a drive appears there, and once at the start of a session for every
drive already there, shows a bubble of Kidux's own that passes like a
module's notice: the drive's name, and that it is in every module's *Open*
and *Save* windows under that name. Nothing is shown when a drive goes.

`appeared`, with `kidux.drives.mounted`, is the pure part, over the text
of /proc/self/mountinfo.
"""

import logging
from collections.abc import Callable

from kidux.drives import mounted, read_mountinfo

log = logging.getLogger("kidux.launcher")

__all__ = ["Drives", "appeared", "mounted"]


def appeared(before: set[str], now: set[str]) -> list[str]:
    """The drives in `now` that were not in `before`, by name."""
    return sorted(now - before)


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
