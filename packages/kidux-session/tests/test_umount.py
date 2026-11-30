"""kidux-umount, the umount a child's session finds first (D129): GIO's
`umount /media/<name>` for a drive Kidux mounted asks the daemon to take it
out, and says why not in the child's language; anything else goes to the
real umount as it was asked."""

import importlib.machinery
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]


def load():
    loader = importlib.machinery.SourceFileLoader("kidux_umount",
                                                  str(HERE / "bin" / "kidux-umount"))
    spec = importlib.util.spec_from_loader("kidux_umount", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


umount = load()


def test_gio_s_way_of_naming_a_drive():
    assert umount.drive_named(["/media/KIDUX"]) == "KIDUX"
    assert umount.drive_named(["/media/Fotos de Ana/"]) == "Fotos de Ana"
    for args in (["/media/KIDUX/inner"], ["/mnt/disk"], ["/media/"], ["/media/.."],
                 ["-l", "/media/KIDUX"], [], ["/media/KIDUX", "/media/USB"]):
        assert umount.drive_named(args) is None


@pytest.fixture
def machine(monkeypatch):
    from kidux import client, drives

    asked, ran = [], []

    class Client:
        answer = None

        def take_out_drive(self, name):
            asked.append(name)
            if Client.answer is not None:
                raise Client.answer

    monkeypatch.setattr(client, "Client", Client)
    monkeypatch.setattr(drives, "connected", lambda: ["KIDUX"])
    monkeypatch.setattr(umount.os, "execv", lambda path, args: ran.append(args))
    monkeypatch.setenv("LANG", "en_US.UTF-8")
    return Client, asked, ran


def test_a_drive_kidux_mounted_is_taken_out_through_the_daemon(machine):
    _client, asked, ran = machine
    assert umount.main(["/media/KIDUX"]) == 0
    assert asked == ["KIDUX"] and ran == []


def test_one_in_use_says_so_and_fails(machine, capsys):
    from kidux import client

    fake, asked, _ran = machine
    fake.answer = client.BusyError("TakeOut failed: ...Error.Busy")
    assert umount.main(["/media/KIDUX"]) == umount.FAILED
    assert capsys.readouterr().err.strip() == (
        "«KIDUX» is still being used. Close its files in your modules and try again.")
    fake.answer = client.DaemonError("TakeOut failed")
    assert umount.main(["/media/KIDUX"]) == umount.FAILED
    assert "could not be taken out" in capsys.readouterr().err


def test_anything_else_goes_to_the_real_umount(machine):
    _client, asked, ran = machine
    umount.main(["/media/USB"])
    umount.main(["-l", "/mnt/disk"])
    assert asked == []
    assert ran == [[umount.REAL, "/media/USB"], [umount.REAL, "-l", "/mnt/disk"]]
