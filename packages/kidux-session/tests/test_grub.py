"""09_kidux's entries from a /boot of the test's own (session.md section 8,
D25, D131): Kidux on the newest whole kernel, Kidux (the version before) on
the one before it with GRUB going on to it by itself, and a kernel an
installation cut left broken passed over: one of dpkg's leftovers, an empty
file, one without its initrd, or with an empty one, or without its
modules."""

import os
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
#: grub-mkconfig_lib's few helpers 09_kidux uses, as Debian's behave.
LIB = """
grub_file_is_not_garbage() {
    [ -f "$1" ] || return 1
    case "$1" in *.dpkg-*|*.rpmsave|*.rpmnew|README*|*/README*) return 1 ;; esac
}
version_sort() { sort -V "$@"; }
make_system_path_relative_to_its_root() { echo "$1"; }
prepare_grub_to_access_device() { echo "search --no-floppy --fs-uuid --set=root 1234"; }
"""


@pytest.fixture
def root(tmp_path):
    (tmp_path / "usr" / "libexec").mkdir(parents=True)
    program = tmp_path / "usr" / "libexec" / "kidux-session"
    program.write_text("#!/bin/sh\n")
    program.chmod(0o755)
    (tmp_path / "boot").mkdir()
    (tmp_path / "grub").mkdir()
    (tmp_path / "grub" / "grub-mkconfig_lib").write_text(LIB)
    return tmp_path


def kernel(root: Path, version: str, *, initrd=True, modules=True, empty=False,
           empty_initrd=False) -> None:
    (root / "boot" / f"vmlinuz-{version}").write_bytes(b"" if empty else b"MZ kernel")
    if initrd:
        (root / "boot" / f"initrd.img-{version}").write_bytes(b"" if empty_initrd
                                                              else b"initrd")
    if modules:
        (root / "lib" / "modules" / version).mkdir(parents=True)


def entries(root: Path) -> str:
    done = subprocess.run(["sh", str(HERE / "grub" / "09_kidux")], capture_output=True,
                          text=True, check=True,
                          env={**os.environ, "KIDUX_GRUB_ROOT": str(root),
                               "pkgdatadir": str(root / "grub"), "GRUB_DEVICE": "/dev/vda1",
                               "GRUB_DEVICE_BOOT": "/dev/vda1",
                               "GRUB_CMDLINE_LINUX_DEFAULT": "quiet splash"})
    return done.stdout


def kernels_of(text: str) -> dict:
    """Each entry's id and the kernel and initrd it starts."""
    found, current = {}, None
    for line in text.splitlines():
        if line.startswith("menuentry"):
            current = line.split("--id ")[1].split()[0]
            found[current] = []
        elif current and line.strip().startswith(("linux", "initrd")):
            found[current].append(line.split()[1].rsplit("/", 1)[1])
    return found


def test_one_kernel_is_kidux_alone(root):
    kernel(root, "6.12.118+deb13-amd64")
    text = entries(root)
    assert kernels_of(text) == {"kidux": ["vmlinuz-6.12.118+deb13-amd64",
                                          "initrd.img-6.12.118+deb13-amd64"]}
    assert "menuentry 'Kidux' --unrestricted --id kidux {" in text
    assert "kidux.boot=kidux\n" in text and "fallback" not in text


def test_two_kernels_give_the_version_before_unrestricted_and_gone_on_to(root):
    kernel(root, "6.12.118+deb13-amd64")
    kernel(root, "6.16.12+deb13-amd64")
    text = entries(root)
    assert kernels_of(text) == {
        "kidux": ["vmlinuz-6.16.12+deb13-amd64", "initrd.img-6.16.12+deb13-amd64"],
        "kidux-previous": ["vmlinuz-6.12.118+deb13-amd64", "initrd.img-6.12.118+deb13-amd64"]}
    assert "menuentry 'Kidux (the version before)' --unrestricted --id kidux-previous {" in text
    assert "kidux.boot=kidux-previous\n" in text
    assert text.index('set fallback="1"') < text.index("menuentry 'Kidux'")
    assert text.index("--id kidux {") < text.index("--id kidux-previous {")


@pytest.mark.parametrize("broken", [dict(initrd=False), dict(empty_initrd=True), dict(empty=True),
                                    dict(modules=False)])
def test_a_newest_kernel_left_broken_is_passed_over(root, broken):
    kernel(root, "6.12.107+deb13-amd64")
    kernel(root, "6.12.118+deb13-amd64")
    kernel(root, "6.16.12+deb13-amd64", **broken)
    assert {key: value[0] for key, value in kernels_of(entries(root)).items()} == {
        "kidux": "vmlinuz-6.12.118+deb13-amd64", "kidux-previous": "vmlinuz-6.12.107+deb13-amd64"}


def test_a_leftover_of_dpkgs_is_no_kernel(root):
    kernel(root, "6.12.118+deb13-amd64")
    (root / "boot" / "vmlinuz-6.16.12+deb13-amd64.dpkg-new").write_bytes(b"MZ")
    assert list(kernels_of(entries(root))) == ["kidux"]


def test_cloud_kernels_only_when_there_is_nothing_else(root):
    kernel(root, "6.12.118+deb13-cloud-amd64")
    kernel(root, "6.12.107+deb13-amd64")
    assert kernels_of(entries(root))["kidux"][0] == "vmlinuz-6.12.107+deb13-amd64"


def test_with_kidux_session_gone_it_writes_nothing(root):
    kernel(root, "6.12.118+deb13-amd64")
    (root / "usr" / "libexec" / "kidux-session").unlink()
    assert entries(root) == ""
