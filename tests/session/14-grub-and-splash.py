"""GRUB's recovery password, the unattended boot, and the boot splash.

And a start after a cut (D131): with a kernel before the newest, a second
entry, Kidux (the version before), unrestricted as Kidux is, every other
entry still asking for the password; the newest kernel's file emptied, the
computer starts all the same, from the second entry, by GRUB's fallback,
and the daemon says so in the audit; a package dpkg left unpacked is
configured when the daemon starts, a child waiting meanwhile; and a package
whose installation was cut while it unpacked, which dpkg leaves to be
reinstalled, is reinstalled when the daemon starts.
"""

import time

from sessionlib import (
    CHILD,
    Machine,
    boot_id,
    catch_the_splash,
    colour_share,
    report,
    root,
    shlex_quote,
    up,
    wait,
)

#: A kernel of Debian's before the machine's own, for the second entry.
BEFORE = "linux-image-6.12.107+deb13-amd64"
AUDIT = "/home/.kidux/state/audit.log"
AS = "runuser -u debian -- /usr/local/bin/kidux-as"
#: A package that takes its time to configure, left unpacked by dpkg.
HALF = r"""set -e
t=/var/tmp/half; rm -rf "$t"; mkdir -p "$t/DEBIAN"
printf 'Package: kidux-test-half\nVersion: 1.0\nArchitecture: all\nMaintainer: Kidux tests <tests@kidux.invalid>\nDescription: a package left half installed\n' > "$t/DEBIAN/control"
printf '#!/bin/sh\n[ "$1" != configure ] || sleep 20\n' > "$t/DEBIAN/postinst"
chmod 755 "$t/DEBIAN/postinst"
dpkg-deb --root-owner-group --build "$t" /var/tmp/kidux-test-half.deb >/dev/null
dpkg --unpack /var/tmp/kidux-test-half.deb >/dev/null
"""
#: A package cut while it unpacks: 1.0 installed, 1.1 in a repository of
#: the machine's own, whose preinst leaves a mark and waits.
CUT_UNIT = "kidux-test-cut"
CUT_MARK = "/var/tmp/cut.mark"
CUT = r"""set -e
base=/var/tmp/cut
dpkg --purge kidux-test-cut >/dev/null 2>&1 || true
rm -rf "$base" /var/tmp/cut.mark; mkdir -p "$base/repo"
for v in 1.0 1.1; do
  t="$base/$v"; mkdir -p "$t/DEBIAN"
  printf 'Package: kidux-test-cut\nVersion: %s\nArchitecture: all\nMaintainer: Kidux tests <tests@kidux.invalid>\nDescription: a package cut while it unpacks\n' "$v" > "$t/DEBIAN/control"
  if [ "$v" = 1.1 ]; then
    printf '#!/bin/sh\necho start >> /var/tmp/cut.mark\nsleep 20\n' > "$t/DEBIAN/preinst"
    chmod 755 "$t/DEBIAN/preinst"
  fi
  dpkg-deb --root-owner-group --build "$t" "$base/kidux-test-cut_${v}_all.deb" >/dev/null
done
DEBIAN_FRONTEND=noninteractive apt-get install -y -o DPkg::Lock::Timeout=600 "$base/kidux-test-cut_1.0_all.deb" >/dev/null
cp "$base/kidux-test-cut_1.1_all.deb" "$base/repo/"
cd "$base/repo"
deb=kidux-test-cut_1.1_all.deb
{ dpkg-deb -f "$deb"; printf 'Filename: ./%s\nSize: %s\nSHA256: %s\n\n' "$deb" "$(stat -c %s "$deb")" "$(sha256sum "$deb" | cut -d' ' -f1)"; } > Packages
printf 'Origin: cut\nLabel: cut\nSuite: cut\nCodename: cut\nDate: %s\nSHA256:\n %s %s Packages\n' "$(date -u '+%a, %d %b %Y %H:%M:%S UTC')" "$(sha256sum Packages | cut -d' ' -f1)" "$(stat -c %s Packages)" > Release
list=/etc/apt/sources.list.d/kidux-test-cut.list
echo "deb [trusted=yes] file:$base/repo ./" > "$list"
apt-get update -o Dir::Etc::sourcelist="$list" -o Dir::Etc::sourceparts=- -o APT::Get::List-Cleanup=0 >/dev/null
"""

#: GRUB's text screen.
BLACK = (0, 0, 0)
#: The firmware's setup screen (OVMF), grey, in the middle of the screen.
FIRMWARE_GREY = (152, 152, 152)
FIRMWARE_BOX = (0.2, 0.15, 0.8, 0.7)


def esc_into_grub(machine: Machine):
    """Esc about once a second through GRUB's hidden second, then 'e':
    the pictures of GRUB's shell and editor. Faster, an Esc lands in the
    firmware's own second and opens its setup screen instead; under a
    loaded machine that second moves, and it can happen at that pace too,
    so a run that ends in the firmware's screen resets the machine and
    tries again."""
    for _ in range(3):
        end = time.monotonic() + 45
        while time.monotonic() < end:
            machine.key("esc")
            time.sleep(0.9)
        shell = machine.screenshot("grub-shell")
        if colour_share(shell, FIRMWARE_GREY, FIRMWARE_BOX) < 0.5:
            machine.key("e")
            time.sleep(1.5)
            return shell, machine.screenshot("grub-edit")
        machine.monitor("system_reset")
    return shell, shell


def run(machine: Machine) -> None:
    config = root("cat /boot/grub/grub.cfg").stdout
    report("GRUB has a recovery password", 'set superusers="kidux"' in config
           and "password_pbkdf2 kidux grub.pbkdf2." in config)
    report("the Kidux entry boots without it", "menuentry 'Kidux' --unrestricted --id kidux" in config)
    debian_entries = [line for line in config.splitlines()
                      if line.lstrip().startswith("menuentry") and "Kidux" not in line]
    report("every other entry needs it",
           debian_entries and all("--unrestricted" not in line for line in debian_entries),
           "\n".join(debian_entries))

    # Try it: reboot and press Esc through GRUB's hidden second. With the menu
    # up, Esc asks for the GRUB shell, which is protected too; 'e' asks to edit
    # the entry. Both should stop at "Enter username:", white text on black.
    before = boot_id()
    root("systemctl reboot", timeout=20)
    shell, edit = esc_into_grub(machine)
    report("GRUB's shell and editor ask for the recovery password",
           colour_share(shell, BLACK) > 0.9 and colour_share(edit, BLACK) > 0.9,
           f"see {shell} and {edit}")

    # Reset without touching a key: the machine has to come up on its own.
    machine.monitor("system_reset")
    splash = catch_the_splash(machine)
    report("and with nobody at the keyboard the machine boots straight through",
           wait(lambda: up() and boot_id() not in ("", before), 240, 3))
    report("showing Kidux's logo while it starts (look at the picture)", splash is not None,
           root("plymouth-set-default-theme; journalctl -b -o cat -u plymouth-start | tail -5").stdout)

    second_entry(machine)
    mended()
    cut_unpacking()


def entries() -> dict:
    """Kidux's entries in grub.cfg, by id: the kernel each starts."""
    found, current = {}, None
    for line in root("cat /boot/grub/grub.cfg").stdout.splitlines():
        if line.startswith("menuentry"):
            current = line.split("--id ")[1].split()[0] if "--id " in line else None
            if current in ("kidux", "kidux-previous"):
                found[current] = line
        elif current in found and line.strip().startswith("linux"):
            found[current] = (found[current], line.split()[1].rsplit("/", 1)[1])
    return found


def second_entry(machine: Machine) -> None:
    newest = root("uname -r").stdout.strip()
    # The machine's own kernel alone first: a machine upgraded since its
    # image was made keeps the kernel it had, which would be the version
    # before in BEFORE's place.
    kept = root("dpkg-query -W -f='${db:Status-Abbrev} ${Package}\\n' 'linux-image-[0-9]*' "
                "| awk '$1 == \"ii\" && $2 !~ /cloud/ { print $2 }'").stdout.split()
    others = [package for package in kept if package != f"linux-image-{newest}"]
    if others:
        root(f"DEBIAN_FRONTEND=noninteractive apt-get purge -y {' '.join(others)} >/dev/null 2>&1",
             timeout=600)
    installed = root(f"DEBIAN_FRONTEND=noninteractive apt-get install -y "
                     f"-o DPkg::Lock::Timeout=600 {BEFORE} 2>&1 | tail -2", timeout=900)
    found = entries()
    report("with a kernel before the newest, Kidux (the version before) joins Kidux, both "
           "unrestricted",
           set(found) == {"kidux", "kidux-previous"}
           and all("--unrestricted" in line for line, _kernel in found.values())
           and found["kidux"][1] == f"vmlinuz-{newest}"
           and found["kidux-previous"][1] == "vmlinuz-6.12.107+deb13-amd64"
           and "menuentry 'Kidux (the version before)'" in found["kidux-previous"][0]
           and 'set fallback="1"' in root("cat /boot/grub/grub.cfg").stdout,
           installed.stdout + str(found))
    config = root("cat /boot/grub/grub.cfg").stdout
    debian_entries = [line for line in config.splitlines()
                      if line.lstrip().startswith("menuentry") and "Kidux" not in line]
    report("and every other entry still asks for the recovery password",
           debian_entries and all("--unrestricted" not in line for line in debian_entries))

    # The newest kernel's file emptied, as a cut could leave it: GRUB goes
    # on to the version before by itself.
    root(f"cp /boot/vmlinuz-{newest} /var/tmp/vmlinuz.keep && : > /boot/vmlinuz-{newest} "
         "&& sync")
    before = boot_id()
    root("systemctl reboot", timeout=20)
    came = wait(lambda: up() and boot_id() not in ("", before), 240, 3)
    cmdline = root("cat /proc/cmdline").stdout
    report("with the newest kernel's file emptied, the computer starts all the same, from the "
           "version before", came and "kidux.boot=kidux-previous" in cmdline, cmdline)
    report("and the daemon says so in the audit",
           '"entry": "kidux-previous"' in root(f"grep '\"started\"' {AUDIT} | tail -1").stdout,
           root(f"tail -3 {AUDIT}").stdout)
    root(f"cp /var/tmp/vmlinuz.keep /boot/vmlinuz-{newest} && rm /var/tmp/vmlinuz.keep && sync")
    root(f"DEBIAN_FRONTEND=noninteractive apt-get purge -y {BEFORE} >/dev/null 2>&1",
         timeout=600)
    before = boot_id()
    root("systemctl reboot", timeout=20)
    report("and from Kidux again once the file is whole",
           wait(lambda: up() and boot_id() not in ("", before), 240, 3)
           and "kidux.boot=kidux" in root("cat /proc/cmdline").stdout.split()
           and "kidux-previous" not in str(entries()),
           root("cat /proc/cmdline").stdout)


def mended() -> None:
    root(f"sh -c {shlex_quote(HALF)}")
    state = lambda: root("dpkg-query -W -f='${db:Status-Abbrev}' kidux-test-half").stdout.strip()
    report("a package dpkg left unpacked", state() == "iU", state())
    root("systemctl restart kidux-daemon")
    waiting = wait(lambda: root(f"{AS} check-access {CHILD}").stdout.split()[:1] == ["updating"],
                   20, 0.5)
    report("is configured when the daemon starts, a child waiting meanwhile",
           waiting and wait(lambda: state() == "ii", 120, 2)
           and wait(lambda: root(f"{AS} check-access {CHILD}").stdout.split()[:1]
                    != ["updating"], 30, 1),
           root(f"grep mend {AUDIT} | tail -2").stdout)
    report("and the audit says the mend started and how it ended",
           '"action": "mend started"' in root(f"cat {AUDIT}").stdout
           and '"action": "mend finished"' in root(f"grep 'mend finished' {AUDIT} | tail -1"
                                                   ).stdout
           and '"outcome": "ok"' in root(f"grep 'mend finished' {AUDIT} | tail -1").stdout,
           root(f"grep mend {AUDIT} | tail -3").stdout)
    root("dpkg --purge kidux-test-half >/dev/null; rm -rf /var/tmp/half /var/tmp/kidux-test-half.deb")


def cut_unpacking() -> None:
    """What a cut leaves while a package unpacks (turning-off-plan.md,
    section 1): dpkg's "to be reinstalled", which the mend reinstalls."""
    root(f"sh -c {shlex_quote(CUT)}", timeout=300)
    state = lambda: root("dpkg-query -W -f='${db:Status-Abbrev} ${Version}' kidux-test-cut"
                         ).stdout.strip()
    root(f"systemd-run --unit={CUT_UNIT} --setenv=DEBIAN_FRONTEND=noninteractive "
         "apt-get install -y kidux-test-cut")
    unpacking = wait(lambda: "start" in root(f"cat {CUT_MARK} 2>/dev/null").stdout, 120, 0.5)
    root(f"systemctl kill -s KILL {CUT_UNIT}")
    wait(lambda: root(f"systemctl is-active {CUT_UNIT}").stdout.strip()
         not in ("active", "activating", "deactivating"), 20, 0.5)
    report("a package whose installation is cut while it unpacks is left to be reinstalled",
           unpacking and state().split()[:1] == ["iHR"],
           state() + "\n" + root("dpkg --audit").stdout)

    ended = lambda: root(f"grep -c 'mend finished' {AUDIT}").stdout.strip()
    before = ended()
    root("systemctl restart kidux-daemon")
    report("and the daemon's mend reinstalls it when the daemon starts, and says it ended well",
           wait(lambda: state() == "ii  1.1", 120, 2)
           and wait(lambda: ended() != before, 30, 1)
           and '"outcome": "ok"' in root(f"grep 'mend finished' {AUDIT} | tail -1").stdout,
           state() + "\n" + root(f"grep mend {AUDIT} | tail -3").stdout)
    root(f"dpkg --purge kidux-test-cut >/dev/null; systemctl reset-failed {CUT_UNIT}; "
         f"rm -rf /var/tmp/cut {CUT_MARK} /etc/apt/sources.list.d/kidux-test-cut.list "
         "/var/lib/apt/lists/*_var_tmp_cut_repo_*")
