"""A start after a cut (D131): the daemon finishes what dpkg left half done
with a job of its own, before any child signs in, and not when there is
nothing to finish or something else installs; and it says which boot entry
started the computer."""

import pytest

from kidux import paths
from kiduxd.accounts import FakeAccounts
from kiduxd.errors import Failed
from kiduxd.gate import Gate
from kiduxd.logind import FakeLogind
from kiduxd.service import Service
from kiduxd.updates import Updates

from test_service import FakeAuthority
from test_updates import FakeRunner


@pytest.fixture
def machine(tmp_path):
    accounts = FakeAccounts()
    accounts.add_user(paths.GREETER_USER, 110)
    runner = FakeRunner(tmp_path / "update.status")
    audit, emitted, started = [], [], []
    updates = Updates(runner, status=runner.status, emit=lambda *signal: emitted.append(signal),
                      audit=lambda action, outcome, **fields: audit.append((action, outcome,
                                                                            fields)))
    half_done = {"answer": True}
    service = Service(gate=Gate(FakeAuthority(accounts), accounts), accounts=accounts,
                      logind=FakeLogind(), updates=updates,
                      audit=lambda action, outcome, **fields: audit.append((action, outcome,
                                                                            fields)),
                      dpkg_half_done=lambda: half_done["answer"])
    service.on_update_started = lambda: started.append(True)

    class Box:
        pass

    m = Box()
    m.service, m.runner, m.updates, m.audit, m.emitted = service, runner, updates, audit, emitted
    m.half_done, m.started = half_done, started
    return m


def test_dpkg_half_done_at_a_start_is_mended_and_children_wait(machine):
    assert machine.service.mend_if_needed() is True
    assert machine.runner.started == ["mend"] and machine.started
    assert machine.updates.job == "mending" and machine.updates.installing()
    assert ("mend started", "ok", {}) in machine.audit

    machine.runner.write("kidux:done:mended\n")
    machine.updates.poll()
    assert not machine.updates.installing()
    assert ("mend finished", "ok", {"detail": ""}) in machine.audit
    assert ("System1", "UpdateFinished", "(ss)", ("mended", "")) in machine.emitted


def test_one_that_fails_says_so_and_is_left_for_the_panel(machine):
    machine.service.mend_if_needed()
    machine.runner.write("kidux:failed:dpkg still has packages half installed\n")
    machine.updates.poll()
    assert ("mend finished", "failed",
            {"detail": "dpkg still has packages half installed"}) in machine.audit
    assert machine.updates.state()[3:5] == ("failed", "dpkg still has packages half installed")


def test_nothing_half_done_or_something_installing_starts_nothing(machine):
    machine.half_done["answer"] = False
    assert machine.service.mend_if_needed() is False
    machine.half_done["answer"] = True
    machine.runner.daily = ("active", "success")
    assert machine.service.mend_if_needed() is False
    machine.runner.daily = ("inactive", "success")
    machine.updates.start("apply")
    assert machine.service.mend_if_needed() is False
    assert machine.runner.started == ["apply"]


def test_an_apt_run_by_hand_that_restarts_the_daemon_is_left_to_finish(machine):
    machine.service.logind.blocked = "shutdown:sleep"   # APT's own, while dpkg runs
    assert machine.service.mend_if_needed() is False
    assert machine.runner.started == [] and not machine.started
    assert not any(action == "mend started" for action, _outcome, _fields in machine.audit)

    def no_answer():
        raise Failed("logind BlockInhibited failed: timed out")

    machine.service.logind.block_inhibited = no_answer
    assert machine.service.mend_if_needed() is False

    machine.service.logind = FakeLogind()               # its block let go
    assert machine.service.mend_if_needed() is True


def test_the_boot_entry_that_started_the_computer_is_said(machine):
    assert machine.service.note_boot_entry("root=/dev/vda1 ro quiet kidux.boot=kidux") == "kidux"
    assert machine.service.note_boot_entry("quiet kidux.boot") == "kidux"
    assert machine.audit == []
    entry = machine.service.note_boot_entry("root=/dev/vda1 kidux.boot=kidux-previous")
    assert entry == "kidux-previous"
    assert ("started", "ok", {"entry": "kidux-previous"}) in machine.audit
    assert machine.service.note_boot_entry("root=/dev/vda1 single") == ""
