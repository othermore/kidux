"""The adult's tools: the files and the text console, opened from the panel
(daemon.md section 17, D127, D128).

One tool is open at a time, each a unit of its own that systemd runs:
`kidux-files.service`, a transient unit with the file manager over a view
of the children's folders, and `kidux-console.service`, a text login on
terminal 9 (F6). The tool lives as long as the adult's unlock, and the
unlock as long as the tool: while a tool is open the token that opened it
does not die of age, and whatever ends the unlock closes the tool first.
A tool closed for being left alone or for the power button takes the token
with it, so that the panel is locked too.

`Tools` holds what is open and why it closed; the machine starts and stops
the units, and `poll` finds a unit that ended by itself.
"""

from dataclasses import dataclass
from typing import Callable

from kidux.log import get_logger

from .errors import Busy, Failed

_log = get_logger("tools")

FILES, CONSOLE = "files", "console"
#: The text console's terminal.
CONSOLE_VT = 9
UNITS = {FILES: "kidux-files.service", CONSOLE: "kidux-console.service"}
#: Why a tool closed, as `Closed` says it: its program ended, the panel asked,
#: the unlock ended, the screen was left alone, the power button or
#: Ctrl+Alt+Escape.
CLOSED, ASKED, LOCKED, IDLE, ATTENTION = "closed", "asked", "locked", "idle", "attention"
#: The reasons the trusted screens may give `Close`.
CLOSE_REASONS = (ASKED, IDLE)
#: The reasons that take the adult's token with the tool: the panel locks.
TAKE_THE_TOKEN = (LOCKED, IDLE, ATTENTION)


@dataclass
class Open:
    tool: str
    unique_name: str
    token: str
    #: The terminal that was in front when the console opened, to go back to.
    back_to: int = 0


class Tools:
    def __init__(self, *, machine, tokens, emit: Callable[[str, str, str, tuple], None],
                 audit: Callable[..., None]) -> None:
        self._machine = machine
        self._tokens = tokens
        self._emit = emit
        self._audit = audit
        self.open: Open | None = None
        #: The last tool that closed and why, for a panel that asks after
        #: finding it closed: ("", "") until one has.
        self.last: tuple[str, str] = ("", "")

    def machine_active_vt(self) -> int:
        return self._machine.active_vt()

    def to_console(self) -> None:
        self._machine.to_console()

    def state(self) -> str:
        return self.open.tool if self.open is not None else "none"

    def start(self, tool: str, unique_name: str, token: str, arguments: list[str],
              back_to: int = 0) -> None:
        """Start `tool`'s unit with `arguments`, for the panel on
        `unique_name` unlocked with `token`; Busy while another is open."""
        if self.open is not None:
            raise Busy(f"a tool is open: {self.open.tool}")
        self._machine.start_tool(tool, arguments)
        self.open = Open(tool, unique_name, token, back_to)
        if unique_name:
            self._tokens.hold(unique_name)

    def close(self, reason: str) -> bool:
        """Close the tool that is open, if one is, for `reason`: its unit
        stopped, and `Closed` said. Whether one was open."""
        if self.open is None:
            return False
        try:
            self._machine.stop_tool(self.open.tool)
        except Failed:
            _log.warning("could not stop the %s", self.open.tool, exc_info=True)
        self._finish(reason)
        return True

    def poll(self) -> bool:
        """Whether the tool is still open: one whose unit has ended by
        itself, its program closed, is closed here with `closed`. A unit
        systemd does not answer about is taken as running."""
        if self.open is None:
            return False
        if self._machine.tool_running(self.open.tool) is False:
            self._finish(CLOSED)
            return False
        return True

    def closes_with(self, unique_name: str) -> bool:
        """Whether the tool open was opened by the panel on `unique_name`
        and lives as long as its unlock: the files. The console is the
        administrator's from the moment it opens, and outlives the panel."""
        return (self.open is not None and bool(unique_name)
                and self.open.unique_name == unique_name)

    def _finish(self, reason: str) -> None:
        was, self.open = self.open, None
        self.last = (was.tool, reason)
        # The console took no token: the panel locked as it opened.
        if was.unique_name and reason in TAKE_THE_TOKEN:
            if self._tokens.revoke_name(was.unique_name):
                self._audit("panel locked", "ok", reason=f"{was.tool} {reason}")
        elif was.unique_name:
            self._tokens.release(was.unique_name)
        if was.tool == CONSOLE:
            try:
                self._machine.back_from_console(was.back_to)
            except Exception:  # noqa: BLE001 — the power button still brings a screen
                _log.warning("could not go back to terminal %s", was.back_to, exc_info=True)
        self._audit(f"{was.tool} closed", "ok", reason=reason)
        self._emit("Tools1", "Closed", "(ss)", (was.tool, reason))
