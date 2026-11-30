"""The drives, taken out on purpose (D129; daemon.md section 18).

kidux-session mounts a USB stick, a USB disk or a card at /media/<its
name> for everyone, and remembers in /run/kidux-drives/<device> the
directory it made for each device (session.md, section 7). A child's
session or the trusted screens ask for one by its name to be taken out:
the daemon finds its device there, so that only a drive Kidux mounted is
ever named (D27), and has systemd run `kidux-drive-out@<device>.service`,
which unmounts it in the system's own mount namespace, never lazily. What
the unit's program says by its status is the answer.
"""

import re
from pathlib import Path

#: What kidux-drive remembers, a file per device holding its directory.
STATE = Path("/run/kidux-drives")
MEDIA = "/media"
#: The unit that takes a drive out, for a device.
UNIT = "kidux-drive-out@{device}.service"
#: `kidux-drive take-out`'s statuses (session.md, section 7).
TAKEN_OUT, NOT_A_DRIVE, BUSY = 0, 3, 4
#: A device's name, as kidux-drive takes it.
DEVICE = re.compile(r"\A[A-Za-z0-9]+\Z")


def is_name(name: str) -> bool:
    """Whether `name` could be a drive's directory under /media."""
    return bool(name) and name not in (".", "..") and "/" not in name and "\0" not in name


def device_of(name: str, state: Path = STATE) -> str | None:
    """The device whose drive Kidux mounted at /media/`name`, or None."""
    if not is_name(name) or not state.is_dir():
        return None
    wanted = f"{MEDIA}/{name}"
    for record in sorted(state.iterdir()):
        if not DEVICE.match(record.name):
            continue
        try:
            directory = record.read_text().strip()
        except OSError:
            continue
        if directory == wanted:
            return record.name
    return None
