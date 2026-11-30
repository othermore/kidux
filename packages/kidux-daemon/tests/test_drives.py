"""A drive taken out (drives.py, D129): who may ask, that only a drive Kidux
mounted is ever named, and each answer of the unit that takes it out, with
its audit line."""

import pytest

from kidux import paths
from kiduxd import drives
from kiduxd.accounts import FakeAccounts
from kiduxd.errors import Busy, Failed, InvalidArgument
from kiduxd.gate import Gate
from kiduxd.logind import FakeLogind
from kiduxd.service import Later, Service

from test_service import ANA, GREETER, FakeAuthority


@pytest.fixture
def machine(tmp_path):
    accounts = FakeAccounts()
    accounts.add_user("admin", 1000, (paths.ADMIN_GROUP, "sudo"))
    accounts.add_user(paths.GREETER_USER, 110)
    accounts.add_user("ana", 3001, (paths.CHILDREN_GROUP, "video"))
    state = tmp_path / "kidux-drives"
    state.mkdir()
    (state / ".lock").write_text("")
    (state / "sdb").write_text("/media/KIDUX\n")
    (state / "sdc1").write_text("/media/Fotos de Ana\n")
    audit, asked = [], []

    class Machine:
        status: int | None = drives.TAKEN_OUT

        def take_out_drive(self, device):
            asked.append(device)
            return self.status

    fake = Machine()
    service = Service(gate=Gate(FakeAuthority(accounts), accounts), accounts=accounts,
                      logind=FakeLogind(),
                      audit=lambda action, outcome, **fields: audit.append((action, outcome,
                                                                            fields)),
                      take_out_drive=fake.take_out_drive)
    service.drives_state = state

    class Box:
        pass

    m = Box()
    m.service, m.fake, m.audit, m.asked, m.state = service, fake, audit, asked, state

    def take_out(caller, name):
        answer = service.dispatch(caller, "Drives1", "TakeOut", name)
        assert isinstance(answer, Later)
        return answer.work()
    m.take_out = take_out
    return m


def test_a_child_takes_out_a_drive_by_its_name(machine):
    assert machine.take_out(ANA, "Fotos de Ana") is None
    assert machine.asked == ["sdc1"]
    assert machine.audit == [("drive taken out", "ok",
                              {"caller": "ana", "drive": "Fotos de Ana", "device": "sdc1"})]


def test_the_trusted_screens_take_one_out_too(machine):
    machine.take_out(GREETER, "KIDUX")
    assert machine.asked == ["sdb"]
    assert machine.audit[0][2]["caller"] == paths.GREETER_USER


def test_only_a_drive_kidux_mounted_is_named(machine):
    for name in ("USB", "", ".", "..", "../KIDUX", "KIDUX/", "lock", ".lock", "sdb"):
        with pytest.raises(InvalidArgument):
            machine.service.dispatch(ANA, "Drives1", "TakeOut", name)
    assert machine.asked == []
    (machine.state / "sdd").write_text("/home/ana\n")
    with pytest.raises(InvalidArgument):
        machine.service.dispatch(ANA, "Drives1", "TakeOut", "ana")


def test_a_drive_in_use_answers_busy_and_is_audited(machine):
    machine.fake.status = drives.BUSY
    with pytest.raises(Busy):
        machine.take_out(ANA, "KIDUX")
    assert machine.audit[-1][:2] == ("drive taken out", "busy")


def test_a_drive_gone_meanwhile_or_a_unit_that_failed(machine):
    machine.fake.status = drives.NOT_A_DRIVE
    with pytest.raises(InvalidArgument):
        machine.take_out(ANA, "KIDUX")
    assert machine.audit[-1][:2] == ("drive taken out", "not a drive")
    for status in (None, 1):
        machine.fake.status = status
        with pytest.raises(Failed):
            machine.take_out(ANA, "KIDUX")
        assert machine.audit[-1][:2] == ("drive taken out", "failed")


def test_device_of_reads_the_records_and_nothing_else(tmp_path):
    assert drives.device_of("KIDUX", tmp_path / "missing") is None
    (tmp_path / "sdb").write_text("/media/KIDUX\n")
    (tmp_path / "x y").write_text("/media/Other\n")
    assert drives.device_of("KIDUX", tmp_path) == "sdb"
    assert drives.device_of("Other", tmp_path) is None
