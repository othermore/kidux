"""The update's unit as the daemon starts it (machine.py, D130): a stop sends
SIGTERM to the script alone and waits fifteen minutes for the step it is
on, as Debian's daily upgrade's unit does."""

from gi.repository import GLib

from kiduxd.machine import SystemMachine
from kiduxd.updates import SCRIPT, STOP_SECONDS, UNIT


class Connection:
    """The system bus, as start_update calls it."""

    def __init__(self):
        self.calls = []

    def call_sync(self, name, path, interface, method, arguments, reply, flags, timeout,
                  cancellable):
        self.calls.append((method, arguments.unpack() if arguments is not None else None))
        return GLib.Variant("(o)", ("/org/freedesktop/systemd1/job/1",))


def test_the_job_is_stopped_gently_and_waited_for():
    connection = Connection()
    SystemMachine(connection).start_update("apply")

    method, (unit, mode, properties, _aux) = connection.calls[0]
    assert (method, unit, mode) == ("StartTransientUnit", UNIT, "fail")
    started = dict(properties)
    assert started["ExecStart"][0][:2] == (SCRIPT, [SCRIPT, "apply"])
    assert started["KillMode"] == "mixed"
    assert started["TimeoutStopUSec"] == STOP_SECONDS * 1_000_000 == 900_000_000
