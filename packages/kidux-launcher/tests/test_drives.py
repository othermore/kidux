"""A drive plugged in is said to the child in a bubble (drives.py, D126): one
there at the start of the session, one that appears afterwards, none for one
that goes, and nothing mounted outside /media."""

from kidux_launcher import drives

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
    assert watcher._known == set()
