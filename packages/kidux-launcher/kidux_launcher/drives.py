"""The drives, said to the child and taken out from the bar (D126, D129;
launcher.md, sections 2 and 5).

kidux-session mounts a USB stick, a USB disk or a card at /media/<its
name> for everyone (session.md, section 7). The launcher watches the mount
table with GIO's own monitor, which needs neither gvfs nor udisks, and:

- when a drive appears there, and once at the start of a session for
  every drive already there, shows a bubble of Kidux's own that passes
  like a module's notice: the drive's name, and that it is in every
  module's *Open* and *Save* windows under that name;
- tells the bar which drives are there, for its button, which is there
  only while one is;
- when a drive goes while its device is still there, so that it was
  taken out on purpose, from the bar or from a module's file window,
  and not pulled out, says in a bubble that it may go now.

Nothing is said of a drive pulled out. `appeared`, `went` and
`kidux.drives.sources` are the pure part, over the text of
/proc/self/mountinfo.
"""

import logging
import os
from collections.abc import Callable

from kidux.drives import IN_USE, NOT_TAKEN_OUT, mounted, read_mountinfo, sources

log = logging.getLogger("kidux.launcher")

__all__ = ["Drives", "appeared", "mounted", "said_of", "went"]


def appeared(before, now) -> list[str]:
    """The drives in `now` that were not in `before`, by name."""
    return sorted(set(now) - set(before))


def went(before, now) -> list[str]:
    """The drives in `before` that are not in `now`, by name."""
    return sorted(set(before) - set(now))


def said_of(outcome: str) -> str | None:
    """What a bubble says of the answer to *Take out*, untranslated, with
    `{name}` in it: nothing for "done", whose drive's going says it may go
    (Drives), that it is in use for "busy", that it was not taken out
    otherwise."""
    if outcome == "done":
        return None
    return IN_USE if outcome == "busy" else NOT_TAKEN_OUT


class Drives:
    """Tells `tell(name)` of each drive there at the start and of each one
    that appears afterwards, `changed(names)` of the drives there whenever
    they change, and `taken_out(name)` of each one taken out."""

    def __init__(self, tell: Callable[[str], None], *,
                 changed: Callable[[list[str]], None] | None = None,
                 taken_out: Callable[[str], None] | None = None,
                 read: Callable[[], str] = read_mountinfo,
                 exists: Callable[[str], bool] = os.path.exists) -> None:
        self._tell = tell
        self._changed = changed or (lambda names: None)
        self._taken_out = taken_out or (lambda name: None)
        self._read = read
        self._exists = exists
        #: Each drive there, by name, and its device.
        self._known: dict[str, str] = {}
        self._monitor = None

    def start(self, watch: bool = True) -> None:
        self._known = sources(self._read())
        for name in sorted(self._known):
            self._say(self._tell, name, "is connected")
        self._say_changed()
        if watch:
            from gi.repository import Gio

            self._monitor = Gio.UnixMountMonitor.get()
            self._monitor.connect("mounts-changed", lambda _monitor: self.changed())

    def changed(self) -> None:
        now = sources(self._read())
        for name in appeared(self._known, now):
            self._say(self._tell, name, "is connected")
        for name in went(self._known, now):
            device = self._known[name]
            if device.startswith("/dev/") and self._exists(device):
                self._say(self._taken_out, name, "was taken out")
            else:
                log.info("drives: %s was pulled out", name)
        if set(now) != set(self._known):
            self._known = now
            self._say_changed()
        self._known = now

    def names(self) -> list[str]:
        return sorted(self._known, key=str.casefold)

    def _say_changed(self) -> None:
        log.info("drives: on the bar: %s", ", ".join(self.names()) or "none")
        try:
            self._changed(self.names())
        except Exception:  # noqa: BLE001 — a button not redrawn is no reason to stop watching
            log.exception("drives: the bar could not show them")

    def _say(self, to: Callable[[str], None], name: str, what: str) -> None:
        log.info("drives: %s %s", name, what)
        try:
            to(name)
        except Exception:  # noqa: BLE001 — a bubble missed is no reason to stop watching
            log.exception("drives: no bubble for %s", name)
