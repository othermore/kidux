"""Turning off and restarting held while something installs (holding.py,
D130): at once when nothing does; held while the daemon's own job
installs, while Debian's daily upgrade runs or systemd does not answer
about it, and while logind holds a block on shutdown; going through when
that ends, whatever the job's outcome; cancelled; replaced by a second
call; and found again by a daemon that starts while one is held."""

import pytest

from kidux import paths
from kiduxd import holding
from kiduxd.accounts import FakeAccounts
from kiduxd.errors import Failed
from kiduxd.gate import Gate
from kiduxd.logind import FakeLogind
from kiduxd.service import Service
from kiduxd.updates import Updates

from test_service import ANA, GREETER, FakeAuthority
from test_updates import FakeRunner


@pytest.fixture
def machine(tmp_path):
    accounts = FakeAccounts()
    accounts.add_user("admin", 1000, (paths.ADMIN_GROUP, "sudo"))
    accounts.add_user(paths.GREETER_USER, 110)
    accounts.add_user("ana", 3001, (paths.CHILDREN_GROUP, "video"))
    runner = FakeRunner(tmp_path / "update.status")
    audit, emitted, watched = [], [], []
    updates = Updates(runner, status=runner.status)
    logind = FakeLogind()

    def build():
        service = Service(gate=Gate(FakeAuthority(accounts), accounts), accounts=accounts,
                          logind=logind, updates=updates,
                          emit=lambda *signal: emitted.append(signal),
                          audit=lambda action, outcome, **fields: audit.append(
                              (action, outcome, fields)))
        service.on_power_pending = lambda: watched.append(True)
        return service

    class Box:
        pass

    m = Box()
    m.service, m.build, m.runner, m.updates, m.logind = build(), build, runner, updates, logind
    m.audit, m.emitted, m.watched, m.file = audit, emitted, watched, tmp_path / "power.pending"
    m.call = lambda caller, method, *args: m.service.dispatch(caller, "System1", method, *args)
    return m


def pending(machine):
    return [args for interface, name, _sig, args in machine.emitted
            if (interface, name) == ("System1", "PowerPending")]


def test_with_nothing_installing_the_computer_turns_off_at_once(machine):
    machine.call(GREETER, "Shutdown")
    assert machine.logind.powered_off and not machine.watched
    assert machine.call(GREETER, "PowerState") == ("", False)
    assert ("shutdown", "ok", {"caller": paths.GREETER_USER}) in machine.audit
    assert not machine.file.exists()


def test_while_the_daemons_job_installs_a_restart_waits_for_its_end(machine):
    machine.updates.start("apply")
    machine.call(GREETER, "Reboot")

    assert not machine.logind.rebooted and machine.watched
    assert machine.call(GREETER, "PowerState") == ("reboot", True)
    assert pending(machine) == [("reboot",)]
    assert ("reboot held", "ok", {"caller": paths.GREETER_USER}) in machine.audit
    assert holding.read(machine.file) == "reboot"
    assert machine.service.poll_power() is True

    machine.runner.write("kidux:done:updated\n")
    machine.updates.poll()
    assert machine.service.poll_power() is False
    assert machine.logind.rebooted
    assert machine.call(GREETER, "PowerState") == ("", False) and not machine.file.exists()


def test_a_job_that_fails_lets_it_go_too(machine):
    machine.updates.start("install", "kidux-module-hello")
    machine.call(ANA, "Shutdown")
    machine.runner.write("kidux:failed:no network\n")
    machine.updates.poll()
    machine.service.poll_power()
    assert machine.logind.powered_off


def test_while_debians_daily_upgrade_runs_or_systemd_does_not_answer_it_waits(machine):
    machine.runner.daily = ("active", "success")
    machine.call(GREETER, "Shutdown")
    assert machine.service.poll_power() and not machine.logind.powered_off
    machine.runner.daily = ("inactive", "success")
    machine.runner.answering = False
    assert machine.service.poll_power() and not machine.logind.powered_off
    machine.runner.answering = True
    assert machine.service.poll_power() is False and machine.logind.powered_off


def test_while_logind_holds_a_block_on_shutdown_it_waits(machine):
    machine.logind.blocked = "shutdown:sleep"
    machine.call(GREETER, "Reboot")
    assert machine.service.poll_power() and not machine.logind.rebooted
    machine.logind.blocked = "sleep"
    assert machine.service.poll_power() is False and machine.logind.rebooted


def test_logind_refusing_for_an_inhibitor_taken_meanwhile_keeps_it_held(machine):
    def refuse():
        raise Failed("logind Reboot failed: Access denied due to active block inhibitor")

    machine.logind.reboot = refuse
    machine.call(GREETER, "Reboot")
    assert machine.call(GREETER, "PowerState") == ("reboot", True)
    assert machine.watched


def test_cancelled_the_computer_stays_on(machine):
    machine.updates.start("apply")
    machine.call(GREETER, "Shutdown")
    machine.call(ANA, "CancelPower")

    assert machine.call(GREETER, "PowerState") == ("", False)
    assert pending(machine) == [("shutdown",), ("",)]
    assert ("shutdown cancelled", "ok", {"caller": "ana"}) in machine.audit
    machine.runner.write("kidux:done:updated\n")
    machine.updates.poll()
    assert machine.service.poll_power() is False and not machine.logind.powered_off


def test_a_second_call_replaces_the_first(machine):
    machine.updates.start("apply")
    machine.call(GREETER, "Shutdown")
    machine.call(GREETER, "Reboot")
    machine.runner.write("kidux:done:updated\n")
    machine.updates.poll()
    machine.service.poll_power()
    assert machine.logind.rebooted and not machine.logind.powered_off


def test_a_daemon_restarted_by_the_update_finds_the_action_held(machine):
    machine.updates.start("apply")
    machine.call(GREETER, "Shutdown")

    again = machine.build()
    assert again.resume_power() is True
    assert again.dispatch(GREETER, "System1", "PowerState") == ("shutdown", True)
    machine.runner.write("kidux:done:updated\n")
    machine.updates.poll()
    assert again.poll_power() is False and machine.logind.powered_off
