"""kidux-drive: which filesystems are mounted by themselves and which are
left alone, the directory each gets, and the options (D126; docs/dev/session.md,
section 7, Drives). The properties are udev's, as the session machine showed
them (files-plan.md, section 1)."""

import importlib.machinery
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def load():
    loader = importlib.machinery.SourceFileLoader("kidux_drive", str(HERE / "bin" / "kidux-drive"))
    spec = importlib.util.spec_from_loader("kidux_drive", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


drive = load()

STICK = {"DEVTYPE": "disk", "ID_BUS": "usb", "ID_FS_TYPE": "vfat", "ID_FS_USAGE": "filesystem",
         "ID_FS_LABEL": "KIDUXFAT", "ID_FS_LABEL_ENC": "KIDUXFAT", "ID_FS_UUID": "8D7B-E8E5"}
PARTITION = {"DEVTYPE": "partition", "ID_BUS": "usb", "ID_FS_TYPE": "exfat",
             "ID_FS_USAGE": "filesystem", "ID_FS_LABEL": "FOTOS", "ID_FS_LABEL_ENC": "FOTOS",
             "ID_PART_ENTRY_SCHEME": "dos", "ID_PART_ENTRY_TYPE": "0x7"}
CARD = {"DEVTYPE": "partition", "ID_FS_TYPE": "vfat", "ID_FS_USAGE": "filesystem",
        "ID_PART_ENTRY_TYPE": "0xc"}
ESP = {"DEVTYPE": "partition", "ID_BUS": "usb", "ID_FS_TYPE": "vfat",
       "ID_FS_USAGE": "filesystem", "ID_PART_ENTRY_SCHEME": "gpt",
       "ID_PART_ENTRY_TYPE": "c12a7328-f81f-11d2-ba4b-00a0c93ec93b"}
ENCRYPTED = {"DEVTYPE": "partition", "ID_BUS": "usb", "ID_FS_TYPE": "crypto_LUKS",
             "ID_FS_USAGE": "crypto"}


def mounted(properties, *, removable=True, system_disk="", live=False):
    return drive.refusal(properties, removable=removable, system_disk=system_disk,
                         live=live) == ""


# --- what is mounted ----------------------------------------------------------

def test_a_stick_a_partition_on_one_and_a_card_are_mounted():
    assert mounted(STICK)
    assert mounted(PARTITION)
    assert mounted(CARD)


def test_a_usb_disk_or_a_card_counts_as_one_to_take_out():
    assert drive.can_be_taken_out({"ID_BUS": "usb"}, "0\n", "")
    assert drive.can_be_taken_out({"ID_BUS": "ata"}, "1\n", "")
    assert drive.can_be_taken_out({}, "0\n", "SD\n")


def test_a_fixed_disk_and_the_computer_s_own_card_are_not():
    assert not drive.can_be_taken_out({"ID_BUS": "ata"}, "0\n", "")
    assert not drive.can_be_taken_out({}, "0\n", "MMC\n")
    assert not mounted(STICK, removable=False)


def test_every_type_listed_is_mounted_and_no_other():
    for kind in ("vfat", "exfat", "ntfs", "ext2", "ext3", "ext4", "iso9660", "udf"):
        assert mounted({**STICK, "ID_FS_TYPE": kind}), kind
    why = drive.refusal({**STICK, "ID_FS_TYPE": "btrfs"}, removable=True, system_disk="",
                        live=False)
    assert "btrfs" in why


def test_an_efi_partition_an_encrypted_volume_and_no_filesystem_are_left_alone():
    assert "EFI" in drive.refusal(ESP, removable=True, system_disk="", live=False)
    assert "encrypted" in drive.refusal(ENCRYPTED, removable=True, system_disk="", live=False)
    assert not mounted({"ID_BUS": "usb", "DEVTYPE": "disk", "ID_PART_TABLE_TYPE": "dos"})


def test_the_computer_s_own_usb_disk_is_left_alone_and_says_why():
    why = drive.refusal(STICK, removable=True, system_disk="mounted at /", live=False)
    assert why == "on a disk the computer uses: mounted at /"


def test_a_live_system_mounts_nothing():
    assert "live" in drive.refusal(STICK, removable=True, system_disk="", live=True)


# --- the computer's own disk ---------------------------------------------------

def disk(*partitions):
    """A disk and its partitions as Machine.devices() gives them."""
    found = [{"numbers": {"8:0"}, "links": {"/dev/sda"},
              "properties": {"DEVTYPE": "disk", "ID_PART_TABLE_TYPE": "gpt"}}]
    for number, properties in enumerate(partitions, start=1):
        found.append({"numbers": {f"8:{number}"} | set(properties.pop("holders", ())),
                      "links": {f"/dev/sda{number}", *properties.pop("links", ())},
                      "properties": properties})
    return found


def test_a_disk_mounted_at_the_root_is_the_computer_s():
    devices = disk({"ID_FS_UUID": "aaaa"}, {"ID_FS_UUID": "bbbb"})
    assert drive.system_use(devices, [("8:2", "/dev/sda2", "/")], set(), []) == "mounted at /"


def test_one_mounted_under_media_only_is_not():
    devices = disk({"ID_FS_UUID": "aaaa"})
    assert drive.system_use(devices, [("8:1", "/dev/sda1", "/media/FOTOS")], set(), []) == ""


def test_ntfs_3g_s_mount_is_found_by_its_source():
    devices = disk({})
    mounts = [("0:52", "/dev/sda1", "/mnt/windows")]
    assert drive.system_use(devices, mounts, set(), []) == "mounted at /mnt/windows"


def test_an_encrypted_root_on_it_is_found_through_its_holder():
    devices = disk({"holders": ["253:0"]})
    assert drive.system_use(devices, [("253:0", "/dev/mapper/root", "/")], set(),
                            []) == "mounted at /"


def test_swap_and_fstab_make_it_the_computer_s():
    devices = disk({"ID_PART_ENTRY_UUID": "1efb3312-0992-49cb-8cd7-299ab2d630f6"},
                   {"ID_FS_UUID": "5E30-7723", "ID_FS_LABEL": "EFI", "ID_FS_LABEL_ENC": "EFI"})
    assert drive.system_use(devices, [], {"8:1"}, []) == "swap"
    for spec in ("PARTUUID=1efb3312-0992-49cb-8cd7-299ab2d630f6", "UUID=5e30-7723",
                 "LABEL=EFI", "/dev/sda2"):
        assert drive.system_use(devices, [], set(), [spec]) == f"in /etc/fstab as {spec}", spec
    assert drive.system_use(devices, [], set(), ["UUID=ffff"]) == ""


def test_fstab_s_noauto_lines_and_comments_name_nothing():
    text = ("# /etc/fstab\n"
            "PARTUUID=1efb / ext4 rw,discard,errors=remount-ro 0 1\n"
            "\n"
            "/dev/sdb1 /media/usb0 auto rw,user,noauto 0 0\n"
            "/dev/sr0 /media/cdrom0 udf,iso9660 user,noauto 0 0\n")
    assert drive.fstab_specs(text) == ["PARTUUID=1efb"]


# --- the name ------------------------------------------------------------------

def never(_name):
    return False


def test_the_name_is_the_label():
    assert drive.name_for(drive.label_of(STICK), False, never) == "KIDUXFAT"


def test_a_label_with_spaces_and_accents_is_kept_as_udev_encodes_it():
    properties = {"ID_FS_LABEL": "Fotos_de_Mar_a", "ID_FS_LABEL_ENC": "Fotos\\x20de\\x20Mar\\xc3\\xada"}
    assert drive.label_of(properties) == "Fotos de María"
    assert drive.name_for(drive.label_of(properties), False, never) == "Fotos de María"


def test_an_odd_label_is_made_safe():
    assert drive.name_for("../a/b", False, never) == "ab"
    assert drive.name_for(".hidden", False, never) == "hidden"
    assert drive.name_for("tab\there\x7f", False, never) == "tabhere"
    assert drive.name_for("x" * 60, False, never) == "x" * 40
    assert drive.name_for("  ", False, never) == "USB"


def test_no_label_is_usb_or_sd_for_a_card():
    assert drive.name_for("", False, never) == "USB"
    assert drive.name_for("", True, never) == "SD"


def test_a_name_taken_is_numbered():
    taken = {"KIDUX", "KIDUX 2"}
    assert drive.name_for("KIDUX", False, taken.__contains__) == "KIDUX 3"
    assert drive.name_for("", False, {"USB"}.__contains__) == "USB 2"


def test_an_empty_directory_left_behind_is_used_again(tmp_path):
    media, state = tmp_path / "media", tmp_path / "state"
    (media / "KIDUX").mkdir(parents=True)
    (media / "FULL").mkdir()
    (media / "FULL" / "x").write_text("x")
    (media / "MOUNTED").mkdir()
    state.mkdir()
    (state / "sdc1").write_text(f"{media / 'REMEMBERED'}\n")
    (media / "REMEMBERED").mkdir()

    class Fake:
        read = staticmethod(lambda path: path.read_text())
        is_mount = staticmethod(lambda path: path.name == "MOUNTED")

    taken = drive.taken_in(media, state, Fake())
    assert not taken("KIDUX") and not taken("NEW")
    assert taken("FULL") and taken("MOUNTED") and taken("REMEMBERED")


# --- the options ------------------------------------------------------------------

def test_nothing_on_a_drive_runs_and_every_file_is_everyone_s():
    for kind in drive.TYPES:
        _, options = drive.options_for(kind)
        assert {"nosuid", "nodev", "noexec", "noatime"} <= set(options.split(",")), kind
    for kind in ("vfat", "exfat", "ntfs"):
        _, options = drive.options_for(kind)
        assert {"uid=0", "gid=0", "fmask=0111", "dmask=0000"} <= set(options.split(",")), kind


def test_a_file_is_on_the_drive_when_it_is_closed():
    assert drive.options_for("vfat") == ("vfat", drive.BASE + ","
                                         + drive.EVERYONE + ",utf8,flush")
    assert drive.options_for("exfat")[1].endswith(",iocharset=utf8,sync")
    assert drive.options_for("ntfs") == ("ntfs-3g", drive.BASE + "," + drive.EVERYONE + ",sync")
    assert drive.options_for("ext4") == ("ext4", drive.BASE + ",sync")


def test_a_disc_is_read_only():
    for kind in ("iso9660", "udf"):
        assert drive.options_for(kind)[1].startswith("ro,")


# --- mount and unmount, on a machine of the test's ---------------------------------

class Machine:
    def __init__(self, properties, *, fail=""):
        self._properties = properties
        self.mounted = {}
        self.fail = fail

    def properties(self, name):
        return dict(self._properties)

    def disk_of(self, name):
        return name.rstrip("0123456789")

    def read(self, path):
        return path.read_text() if path.exists() else ""

    removable = staticmethod(lambda disk: "1\n")
    card_type = staticmethod(lambda disk: "")
    devices = staticmethod(lambda disk: [])
    mounts = staticmethod(lambda: [])
    swaps = staticmethod(lambda: set())
    fstab = staticmethod(lambda: "")
    live = staticmethod(lambda: False)

    def mount(self, kind, options, device, directory):
        if self.fail:
            return self.fail
        self.mounted[directory] = (kind, options, device)
        return ""

    def is_mount(self, directory):
        return directory in self.mounted

    def unmount(self, directory):
        del self.mounted[directory]
        return ""

    #: What detach answers: "" or "busy".
    held = ""

    def write_out(self, directory):
        self.written = directory

    def detach(self, directory):
        if self.held:
            return self.held
        del self.mounted[directory]
        return ""


def test_mount_makes_the_directory_and_unmount_takes_it_away(tmp_path, capsys):
    media, state = tmp_path / "media", tmp_path / "state"
    machine = Machine(STICK)

    assert drive.mount("sdb", machine, media, state) == 0
    assert machine.mounted == {media / "KIDUXFAT": ("vfat", drive.OPTIONS["vfat"][1], "sdb")}
    assert (state / "sdb").read_text().strip() == str(media / "KIDUXFAT")

    assert drive.mount("sdc", Machine(STICK), media, state) == 0
    assert (media / "KIDUXFAT 2").is_dir()

    assert drive.unmount("sdb", machine, state) == 0
    assert not (media / "KIDUXFAT").exists() and not (state / "sdb").exists()
    assert "sdb unmounted from" in capsys.readouterr().err


def test_a_drive_left_alone_makes_nothing(tmp_path, capsys):
    media, state = tmp_path / "media", tmp_path / "state"
    assert drive.mount("sdb1", Machine(ESP), media, state) == 0
    assert not media.exists() or not any(media.iterdir())
    assert "left alone: an EFI system partition" in capsys.readouterr().err


def test_a_mount_that_fails_leaves_no_directory(tmp_path):
    media, state = tmp_path / "media", tmp_path / "state"
    assert drive.mount("sdb", Machine(STICK, fail="wrong fs type"), media, state) == 1
    assert not (media / "KIDUXFAT").exists() and not (state / "sdb").exists()


def test_unmount_of_a_drive_already_unmounted_takes_the_directory_away(tmp_path):
    media, state = tmp_path / "media", tmp_path / "state"
    machine = Machine(STICK)
    drive.mount("sdb", machine, media, state)
    machine.mounted.clear()        # systemd unmounted it as the device went
    assert drive.unmount("sdb", machine, state) == 0
    assert not (media / "KIDUXFAT").exists()


def test_take_out_writes_the_drive_out_unmounts_it_and_takes_its_directory_away(
        tmp_path, capsys):
    media, state = tmp_path / "media", tmp_path / "state"
    machine = Machine(STICK)
    drive.mount("sdb", machine, media, state)
    assert drive.take_out("sdb", machine, state) == drive.TAKEN_OUT
    assert machine.written == media / "KIDUXFAT" and not machine.mounted
    assert not (media / "KIDUXFAT").exists() and not (state / "sdb").exists()
    assert "sdb taken out of" in capsys.readouterr().err


def test_a_drive_in_use_is_not_taken_out_and_nothing_changes(tmp_path, capsys):
    media, state = tmp_path / "media", tmp_path / "state"
    machine = Machine(STICK)
    drive.mount("sdb", machine, media, state)
    machine.held = "busy"
    assert drive.take_out("sdb", machine, state) == drive.BUSY
    assert media / "KIDUXFAT" in machine.mounted
    assert (media / "KIDUXFAT").is_dir() and (state / "sdb").exists()
    assert "still in use" in capsys.readouterr().err
    machine.held = "Invalid argument"
    assert drive.take_out("sdb", machine, state) == 1
    assert (state / "sdb").exists()


def test_only_a_drive_kidux_mounted_is_taken_out(tmp_path):
    media, state = tmp_path / "media", tmp_path / "state"
    machine = Machine(STICK)
    assert drive.take_out("sdb", machine, state) == drive.NOT_A_DRIVE
    drive.mount("sdb", machine, media, state)
    machine.mounted.clear()        # pulled out, or taken out already
    assert drive.take_out("sdb", machine, state) == drive.NOT_A_DRIVE


def test_the_program_takes_a_device_name_and_nothing_else():
    assert drive.main(["mount", "../sda"]) == 2
    assert drive.main(["eject", "sdb"]) == 2
    assert drive.main(["take-out", "sdb/.."]) == 2
