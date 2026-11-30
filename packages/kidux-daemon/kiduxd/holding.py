"""Turning off and restarting held while packages are being installed
(D130; daemon.md section 13).

Asked to turn the computer off or to restart it while something installs,
the daemon keeps the action as pending and asks logind when nothing
installs any more. Pending, the action is kept where the update job's
status is, in the daemon's runtime directory, which a restart of the
daemon keeps (RuntimeDirectoryPreserve), so that a daemon an update
replaces finds it again.

Something installs while the daemon's own job installs or removes, while
Debian's daily upgrade runs or systemd does not answer about it (D124),
and while logind holds a block on shutdown: APT takes one for as long as
dpkg runs, which logind holds against everyone, root included, on systemd
257 (turning-off-plan.md, section 1), so that an apt run by hand is waited
for too.
"""

import os
from pathlib import Path

#: The two actions, as System1's methods are named.
SHUTDOWN, REBOOT = "shutdown", "reboot"
ACTIONS = (SHUTDOWN, REBOOT)
PENDING = Path(os.environ.get("KIDUX_POWER_PENDING", "/run/kidux/power.pending"))
#: How often a pending action asks whether anything still installs, in seconds.
POLL_SECONDS = 2


def read(path: Path = PENDING) -> str:
    """The action pending, or "" when none is."""
    try:
        action = path.read_text().strip()
    except OSError:
        return ""
    return action if action in ACTIONS else ""


def write(action: str, path: Path = PENDING) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(action + "\n")


def clear(path: Path = PENDING) -> None:
    path.unlink(missing_ok=True)


def blocked(block_inhibited: str) -> bool:
    """Whether logind's BlockInhibited, "shutdown:sleep", holds a shutdown."""
    return "shutdown" in block_inhibited.split(":")


def refused_for_a_block(error: Exception) -> bool:
    """Whether logind refused the action for an inhibitor taken meanwhile."""
    return "inhibitor" in str(error)
