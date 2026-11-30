"""A drive plugged in is said to the child in a bubble (drives.py, D126): one
there at the start of the session, one that appears afterwards, none for one
pulled out, and nothing mounted outside /media. The bar's button has the
drives there, and goes with the last (D129); one taken out on purpose, whose
device is still there, is said to be ready to go, and each answer to *Take
out* has its words."""

from gi.repository import Gio

from kidux import drives as kidux_drives
from kidux_launcher import daemon, drives

ROOT = "22 1 254:1 / / rw,relatime shared:1 - ext4 /dev/vda1 rw,discard\n"
EFI = "26 22 254:15 / /boot/efi rw,relatime shared:5 - vfat /dev/vda15 rw,fmask=0077\n"
STICK = ("301 22 8:0 / /media/KIDUX rw,nosuid,nodev,noexec,noatime shared:180 - vfat /dev/sda "
         "rw,fmask=0111,dmask=0000,utf8,flush\n")
TWIN = "302 22 8:16 / /media/KIDUX\\0402 rw,nosuid shared:181 - vfat /dev/sdb rw\n"
DEEPER = "303 22 8:32 / /media/KIDUX/inner rw shared:182 - ext4 /dev/sdc rw\n"
ELSEWHERE = "304 22 8:48 / /mnt/disk rw shared:183 - ext4 /dev/sdd rw\n"


def test_the_drives_are_the_mounts_directly_under_media():
    assert drives.mounted(ROOT + EFI + STICK + TWIN + DEEPER + ELSEWHERE) == {"KIDUX", "KIDUX 2"}
    assert drives.mounted(ROOT + EFI) == set()


def test_one_that_appears_is_new_and_one_that_goes_is_not():
    assert drives.appeared({"KIDUX"}, {"KIDUX", "FOTOS", "ABC"}) == ["ABC", "FOTOS"]
    assert drives.appeared({"KIDUX", "FOTOS"}, {"KIDUX"}) == []


class Table:
    """The mount table, changed by the test."""

    def __init__(self, text):
        self.text = text

    def __call__(self):
        return self.text


def test_a_drive_there_at_the_start_is_said_once():
    told = []
    watcher = drives.Drives(told.append, read=Table(ROOT + STICK))
    watcher.start(watch=False)
    assert told == ["KIDUX"]
    watcher.changed()
    assert told == ["KIDUX"]


def test_a_drive_plugged_in_is_said_and_one_pulled_out_is_not():
    told = []
    table = Table(ROOT)
    watcher = drives.Drives(told.append, read=table)
    watcher.start(watch=False)
    assert told == []

    table.text = ROOT + STICK
    watcher.changed()
    assert told == ["KIDUX"]

    table.text = ROOT
    watcher.changed()
    assert told == ["KIDUX"]

    table.text = ROOT + STICK + TWIN
    watcher.changed()
    assert told == ["KIDUX", "KIDUX", "KIDUX 2"]


def test_a_mount_outside_media_is_not_a_drive():
    told = []
    table = Table(ROOT)
    watcher = drives.Drives(told.append, read=table)
    watcher.start(watch=False)
    table.text = ROOT + ELSEWHERE + DEEPER
    watcher.changed()
    assert told == []


def test_a_bubble_that_fails_does_not_stop_the_watch():
    def fails(_name):
        raise RuntimeError("no bubble")

    table = Table(ROOT + STICK)
    watcher = drives.Drives(fails, read=table)
    watcher.start(watch=False)
    table.text = ROOT
    watcher.changed()
    assert watcher._known == {}


def test_the_drives_are_read_with_their_devices():
    assert kidux_drives.sources(ROOT + STICK + TWIN) == {"KIDUX": "/dev/sda",
                                                        "KIDUX 2": "/dev/sdb"}


def test_the_bar_has_the_drives_there_and_none_after_the_last():
    shown = []
    table = Table(ROOT)
    watcher = drives.Drives(lambda name: None, changed=shown.append, read=table)
    watcher.start(watch=False)
    table.text = ROOT + STICK
    watcher.changed()
    table.text = ROOT + STICK + TWIN
    watcher.changed()
    watcher.changed()                  # nothing new: the button is not redrawn
    table.text = ROOT
    watcher.changed()
    assert shown == [[], ["KIDUX"], ["KIDUX", "KIDUX 2"], []]


def test_one_taken_out_is_said_and_one_pulled_out_is_not():
    devices = {"/dev/sda"}
    taken = []
    table = Table(ROOT + STICK + TWIN)
    watcher = drives.Drives(lambda name: None, taken_out=taken.append, read=table,
                            exists=lambda path: path in devices)
    watcher.start(watch=False)
    table.text = ROOT + TWIN           # sda unmounted, and still plugged in
    watcher.changed()
    table.text = ROOT                  # sdb pulled out: its device is gone
    watcher.changed()
    assert taken == ["KIDUX"]


def test_each_answer_to_take_out_has_its_words():
    assert drives.said_of("done") is None
    assert drives.said_of("busy") == kidux_drives.IN_USE
    assert drives.said_of("failed") == kidux_drives.NOT_TAKEN_OUT
    assert daemon.outcome_of("org.kidux.Daemon1.Error.Busy") == "busy"
    for name in ("org.kidux.Daemon1.Error.InvalidArgument", "org.kidux.Daemon1.Error.Failed",
                 "org.freedesktop.DBus.Error.NoReply", ""):
        assert daemon.outcome_of(name) == "failed"


class Connection:
    """The system bus as the launcher's take_out uses it: the call answered
    at once, with nothing or with an error."""

    def __init__(self, error=None):
        self.error = error
        self.calls = []

    def call(self, name, path, interface, method, arguments, reply, flags, timeout, cancel,
             finished):
        self.calls.append((interface, method, arguments.unpack()))
        finished(self, None)

    def call_finish(self, result):
        if self.error is not None:
            raise self.error


def test_take_out_asks_the_daemon_and_says_how_it_went():
    told = []
    busy = Gio.DBusError.new_for_dbus_error("org.kidux.Daemon1.Error.Busy", "in use")
    failed = Gio.DBusError.new_for_dbus_error("org.kidux.Daemon1.Error.Failed", "no")
    for error in (None, busy, failed):
        client = type("Client", (), {})()
        client.connection = Connection(error)
        system = daemon.SystemDaemon.__new__(daemon.SystemDaemon)
        system._username, system._client = "ana", client
        system.take_out("KIDUX", told.append)
        assert client.connection.calls == [("org.kidux.Daemon1.Drives1", "TakeOut", ("KIDUX",))]
    assert told == ["done", "busy", "failed"]
