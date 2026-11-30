# Files plan — a drive that mounts itself, the adult's files, and a text login from the panel

A family moves a file between two Kidux computers with what it has at
hand, a USB stick or a camera's card, and the adult who looks after a
computer sometimes has to reach a child's files, or a shell. Kidux has no
way to do any of the three:

- a USB stick or an SD card plugged into a Kidux computer is not mounted,
  so no module's *Open* or *Save* window shows it;
- an adult has no tool to look at a child's files, to copy one from a
  drive into a child's folder or from one child to another, or to delete
  one;
- a text login is reached only from the boot menu, with the recovery
  password and a word added to the kernel's line, or over SSH from
  another computer.

This plan gives Kidux the three:

1. **A drive mounts itself** (D126): a USB stick, a USB disk or an SD card
   is mounted when it is plugged in, whoever is at the computer, and every
   child and the adult read and write it.
2. **The adult's files** (D127): a file manager opened from the adult
   panel, which shows every child's folders and the drives, reads and
   writes them, and nothing else of the computer.
3. **A text login from the panel** (D128): a button that opens a text
   console asking for the administrator's name and password.

It follows phase-4c-plan.md's rules (section 3 there) and D93: a commit
per step, partial tests while building and never the battery, each
package at its next version at its first change and `~dev` builds of it
until the owner says yes.

## 1. What happens today

Read from the tree on 2026-11-29:

- **Nothing mounts a drive.** `40-kidux-children.rules` answers polkit's
  `org.freedesktop.udisks2.filesystem-mount` with *yes* for a child, and
  no package of Kidux's depends on `udisks2`, on `gvfs` or on a program
  that would ask. A stick plugged in is a block device and no more.
- **A module reaches a child's files through its own file window**
  (modules.md section 2, D42, D76): Chromium's for a web module, with
  downloads asking where to keep a file; a program's own for the others.
  A child has no file manager (requirements.md 3.2).
- **A page never opens a file by its address**: the Chromium policy blocks
  every address but the server's, the modules' hosts and `blob:`, so
  `file:` stays closed whatever is mounted.
- **The text logins are off** (session.md section 6):
  `getty@.service.d/kidux.conf` makes every `getty@tty*` conditional on
  `kidux.console` in the kernel's command line, `NAutoVTs=0`, and
  Ctrl+Alt+F*n* in a child's session is refused by polkit. The trusted
  screens run `cage` without `-s`, where no key asks for another
  terminal.
- **The adult is a password, not an account** (architecture.md, *Accounts
  and groups*): the panel is a screen of `kidux-greeter`'s, run as
  `_greetd`, and everything it changes it asks of the daemon with the
  token of the adult's unlock (D6, D26). The administrator, the account
  with `sudo` made when the computer was installed, is somebody else.
- **The daemon switches terminals through logind** (`machine.switch_to`),
  terminal 7 for greetd and a child's session, 8 for the lock screen
  (`kidux-locker@.service`).
- **The panel locks itself** after `idle_lock_minutes` without a touch:
  the view's own timer, and the daemon's token, which dies after the same
  minutes without a call (panel.md section 3, *Leaving*).
- **Debian 13's kernel** has `vfat` and `exfat` as modules and no
  `ntfs3`; `ntfs-3g` is in trixie. `mount` is util-linux 2.41, with
  `X-mount.idmap`; systemd is 257. Thunar 4.20 and pcmanfm-qt 2.1 are in
  trixie.
- **The session tests' machine has no USB controller**
  (`tests/lib/sessionlib.py`, `Machine.boot`): nothing can be plugged
  into it while it runs.

Found by step F1, on the session machine with a USB controller (kernel
6.12.118, systemd 257, util-linux 2.41.5, cage 0.2.0, labwc 0.8,
Thunar 4.20.2), 2026-11-29:

- **A drive, as udev sees it.** A stick is `ID_BUS=usb` with `removable`
  1. A filesystem on the whole stick has `ID_FS_TYPE` and
  `ID_FS_USAGE=filesystem` on the disk itself; on a partitioned one, on
  its partition (`DEVTYPE=partition`), the disk carrying only
  `ID_PART_TABLE_TYPE`. `/etc/fstab` names the system's filesystems by
  `PARTUUID=`.
- **A drive, mounted for everyone.** At `/media/<label>` with
  `nosuid,nodev,noexec,noatime,uid=0,gid=0,fmask=0111,dmask=0000`, a
  child, `_greetd` and the administrator create, read and delete files
  and folders on FAT, exFAT and NTFS, and a name with an accent is kept
  (`utf8` for FAT, `iocharset=utf8` for exFAT, ntfs-3g by itself).
- **How soon a file is on the drive**, 50 MB on the machine's emulated
  stick, from when `cp` returns. FAT: 30 seconds without an option, the
  kernel's own delay; at once with `flush`, the copy taking 0.5 s; with
  `sync` the copy takes 85 s. exFAT, which has no `flush`: 30 seconds
  without an option; at once with `sync`, the copy taking 2.8 s. NTFS
  through ntfs-3g: 30 seconds without an option; at once with `sync`, the
  copy taking 23 s. Pulled out five seconds after the copy, with nothing
  unmounted, FAT with `flush`, exFAT with `sync` and NTFS with `sync` each
  hold the whole file; FAT is left marked dirty, with a wrong count of
  free space, which the next computer's check mends, and exFAT is clean.
  A real stick is slower than the emulated one; the times are for
  comparing the options.
- **ntfs-3g** is a program that serves the filesystem: mounted from a
  login it ends with the login (`KillUserProcesses`); mounted by a unit it
  lives in the unit, for as long as the unit is up. Installing it rebuilds
  the initramfs (its hook).
- **What a file window shows.** Neither udisks2 nor gvfs is on the
  machine; Thunar's recommendations would bring both. Chromium's *Save*
  (hello-web) is GTK's window, which lists a mount under `/media` by
  itself, by its label, in its side pane, with an eject button that
  cannot work (no udisks, and a user may not unmount). ScratchJr is
  Electron, whose windows are the same; not opened. Kig's *Open* is Qt's
  own window, not KDE's (no KDE platform plugin is installed), and in
  English: its side pane has *Computer* and the child's home, not the
  drive, which is reached through *Computer*, `/` and `media`.
  Thunderbird's was not tried: Mail is not on the machine.
- **A child's home under another owner.** The option is
  `X-mount.idmap=u:<child's uid>:<_greetd's uid>:1 g:<child's
  gid>:<_greetd's gid>:1`, the child's ids first; the other way round
  shows every file as nobody's. Through it `_greetd`, with no capability
  and `no_new_privs`, lists the home, whose mode is the child's alone,
  writes a file, makes and deletes a folder; on the disk they are the
  child's, and a file copied from Leo's view to Marta's is Marta's.
  Nothing of it is seen outside the namespace; a tmpfs over `/home` hides
  `/home/.kidux` and the administrator's home. In a unit with
  `PrivateMounts=yes`, a drive mounted after the unit started appears in
  its `/media`, and goes when it is unmounted outside.
- **A file manager under `cage`: neither is usable.** cage 0.2.0 never
  answers a program's second window: Thunar's windows for a new folder,
  for the properties, for *Open with* and for the question before a
  delete are made and never shown, and one that waits for an answer
  leaves the main window waiting with it. pcmanfm-qt 2.1 is the same, and
  besides in English, without icons, and with places of its own
  (*Desktop*, *Computer*, *Applications*, *Network*).
- **Thunar inside a labwc of its own works.** labwc, run as `_greetd` as
  a program of `cage`'s with a configuration that maximises Thunar's main
  window and floats its others, each with a frame and a close button:
  Thunar covers the panel; a question or a new folder's name is centred
  over it; a copy's progress floats over it; a file that is there already
  asks *Replace*, *Rename* or *Skip*; a delete asks first, and deletes
  for good, since there is no trash without gvfs; its close button ends
  Thunar, labwc and the unit, and the screen under it is back. Its words
  follow `LANG`. It needs a session bus, given its own
  (`dbus-run-session`), on which its settings' service (xfconfd) starts;
  its settings are a `thunar.xml` written into its home. Its side pane is
  `gtk-3.0/bookmarks`, the home and *File System* hidden by
  `hidden-bookmarks`; a mounted drive appears besides under *Devices*,
  with an eject button whatever `misc-volume-management` says, and as
  `_greetd` the eject fails. Its size at a display scale other than 100 %
  was not seen: the machine is at 100 %.
- **What Thunar offers that must not be there.** *Open Terminal Here*, a
  custom action of `/etc/xdg/Thunar/uca.xml`, and *Set as wallpaper* come
  from its plugins in `/usr/lib/x86_64-linux-gnu/thunarx-3`, and go with
  an empty tmpfs over that directory; *Send to*'s programs are
  `/usr/share/Thunar/sendto`, and go the same way. *Open with* lists the
  applications of `/usr/share/applications`, none with a tmpfs over it;
  but its *Use a custom command*, which a double click on a file with no
  application opens too, cannot be taken away by a setting, and what is
  typed there runs as `_greetd`. No trash, no network. Installed without
  recommendations Thunar is 15 packages, with no terminal; with them, 64.
- **The file manager closed to a child.** Without an override a child's
  session starts Thunar by its name, through `org.freedesktop.FileManager1`
  and `org.xfce.FileManager` on its session bus (Thunar's own user unit,
  `thunar.service`), and `xdg-open` on a folder starts the file manager
  installed. With `/usr/bin/thunar` given to `root:_greetd`, mode `0750`
  (`dpkg-statoverride`): by its name (`thunar` or `Thunar`) it is refused;
  `xdg-open` says it cannot run it; the D-Bus calls start `thunar.service`,
  which fails (`203/EXEC`), the caller waiting for its timeout; the
  program cannot be copied. `_greetd` runs it.
- **A text login on terminal 9.** `agetty` in a unit as `getty@.service`
  runs it shows its prompt on terminal 9 after logind's `SwitchTo(9)`;
  `Type=idle` delays it up to five seconds, the terminal black meanwhile.
  The font is the kernel's 8x16, read well at 1280x800; console-setup,
  with its Terminus fonts, is in Kidux's image and was not on the test
  machine. The administrator logs in; `exit` ends the unit, and terminal
  9 stays in front, black, until something switches.
- **The keys that lead away from it.** With nothing done, Alt+F7,
  Ctrl+Alt+F7 and Alt+Left lead to terminal 7, Alt+Right to terminal 1;
  Alt+F8 and Ctrl+Alt+F2 lead nowhere while no program holds those
  terminals. After `VT_LOCKSWITCH` every key leads nowhere, and logind's
  `SwitchTo` answers yes and switches nothing until `VT_UNLOCKSWITCH`.
  With the console's keymap rid of its `Console_*`, `Incr_Console`,
  `Decr_Console` and `Last_Console` (`dumpkeys --full-table` through
  `sed` into `loadkeys`, a hundredth of a second) every key leads nowhere,
  `SwitchTo(7)` works, and the saved keymap loaded again gives them back.
  The keymap is the text terminals' only: a compositor reads the keyboard
  itself. Back on terminal 7, its screen draws.

What the steps take from it: FAT is mounted with `flush`, exFAT and NTFS
with `sync`; the file manager is Thunar, run inside a labwc of its own
under the trusted screen's `cage` (decided by the owner on F1's report,
2026-11-29), in a unit whose walls leave a command typed into *Open with*
no more than the file manager itself can do; the console's keys are taken
away through its keymap, which leaves logind's switch working; the
console's unit is `Type=simple`; KDE's modules need their own way to the
drive in Qt's window.

## 2. Steps

| Step | What | Size |
|---|---|---|
| F1 | Found on the machine first: a drive mounted for everyone, what each file window shows, a child's home under another owner, a file manager on a trusted screen, a text login on a terminal of its own | M |
| F2 | A drive mounts itself: the rule, its unit and its program, with their tests | M |
| F3 | The child is told: the launcher's bubble, and KDE's file window if it needs a place | S |
| F4 | The daemon: the adult's tools, and the view of the children's folders | M |
| F5 | The panel: the Files page, and what a tool open does to the panel's idle lock | M |
| F6 | The text login: its unit, the daemon's part, the panel's row | M |
| F7 | The documents, in both languages, and closing | M |
| F8 | A drive is taken out from the bar, and what the review of F1 to F7 sends back | M |

F1 decides the details of the others and is done first; nothing is
committed before it but this plan. F2 and F3 stand on their own: once
they are built, the owner's case, a saved game carried on a stick, works.
F1 to F7 are built; F8 is to be built.

### F1 — Found on the machine first

On the machine left up (`tests/run vm up`), as root, started by hand with
a USB controller (`-device qemu-xhci`) so that a drive can be plugged in
from QEMU's monitor (`drive_add` and `device_add usb-storage` with an
image file formatted beforehand). Each finding is written into section 1,
in place of *to be confirmed*.

1. *A drive, mounted for everyone.* A FAT image and an exFAT one, each
   plugged in and mounted by hand at `/media/<label>` with the options of
   F2. Noted: that a child (`kidux-as`, or a child's session) creates,
   reads and deletes a file there, and so does `_greetd`; how long a
   50 MB file takes to be on the drive after `cp` returns, with `flush`
   and with `sync` on FAT, and with `sync` and without on exFAT
   (`/proc/meminfo`'s `Dirty`, or the image read from the host after
   `device_del` with no unmount); whether a drive pulled out that way,
   five seconds after a copy ended, holds the whole file.
2. *What a file window shows.* With the drive mounted: Chromium's *Open*
   in a web module (`hello-web` or Scratch), its *Save*; Thunderbird's
   attach window if Mail is installed; a KDE program's (Kig); ScratchJr's.
   Noted for each: whether the drive is listed by its name in the side
   pane, and if not, whether `/media` can be reached at all. Whether
   `udisks2` or `gvfs` is on the machine, and what pulled it in.
3. *A child's home under another owner.* In a mount namespace of its own
   (`unshare -m`), `mount --bind -o X-mount.idmap=…` of a child's home
   with the child's uid and gid mapped to `_greetd`'s. Noted: the exact
   option that maps them the right way round; that `_greetd`, with no
   capability, lists the home, whose mode is the child's alone, creates a
   file in it, and that the file is the child's on the disk; that a file
   copied from one child's view to another's is the second child's; that
   nothing of it is seen outside the namespace; and that a drive plugged
   in after the namespace was made appears in its `/media`.
4. *A file manager on a trusted screen.* Thunar, and pcmanfm-qt if Thunar
   fails a point, started as `_greetd` in that namespace, on the sign-in
   screen's `cage` (`WAYLAND_DISPLAY` and `XDG_RUNTIME_DIR` of
   `_greetd`'s), with a home of its own on a tmpfs and no session bus but
   the one it is given (`dbus-run-session` if it needs one). Noted: that
   it draws over the panel and the panel is back when its window closes;
   how `cage` shows its other windows, renaming, the question before a
   delete, a copy's progress, a file that exists already; its side pane,
   with the children's folders as bookmarks and the drives; what a double
   click on a file does; what it offers that must not be there (a
   terminal, *Open with*, a trash that is not there, a network, an eject
   that cannot work) and how each is taken away or fails; its language
   from `LANG`; its size at the machine's display scale. What installing
   it pulls in, with and without recommended packages, and that no
   terminal comes with it (`kidux-session` conflicts with every
   `x-terminal-emulator`).
5. *The file manager closed to a child.* With it installed: what a
   child's session can start. `xdg-open` on a folder; a call to
   `org.freedesktop.FileManager1` on the child's session bus, which is
   what Chromium's *Show in folder* makes and which D-Bus may answer by
   starting the file manager; the program's own name from a module that
   runs what it is told. Then the same after `dpkg-statoverride` has
   given its program to `root:_greetd`, mode `0750`.
6. *A text login on a terminal of its own.* `agetty` run by hand as a
   unit on `tty9`, the daemon's `switch_to(9)` (`busctl` on logind's
   `SwitchTo`). Noted: that the prompt shows, in a font that can be read
   (and on a screen wider than 2000 pixels, which font the console has);
   that the administrator logs in and `exit` ends the unit; what Alt+F7,
   Alt+F8 and Alt+Left do from that console; that they do nothing after
   `VT_LOCKSWITCH` on the console, or with the console's keymap rid of
   its `Console_*` keys (`loadkeys`), and that logind's `SwitchTo` still
   works then, or what has to be undone first; that going back to
   terminal 7 or 8 leaves the trusted screen drawing and taking keys.

The step **stops, and the designer is told**, if: a child's home cannot
be shown under another owner (point 3); neither file manager is usable
under `cage` (point 4); or no way keeps a child from starting the file
manager (point 5).

### F2 — A drive mounts itself

`kidux-session`, which owns the machine's doors.

**What is mounted.** A filesystem on a drive that can be taken out:

- the device is a partition, or a whole drive with a filesystem and no
  partition table, whose `ID_FS_USAGE` is `filesystem`;
- its drive is removable: `ID_BUS` is `usb`, or the drive's `removable`
  is 1, or it is an SD card (`mmcblk*` whose `device/type` is `SD`);
- its type is `vfat`, `exfat`, `ntfs`, `ext2`, `ext3`, `ext4`, `iso9660`
  or `udf`;
- it is not an EFI system partition, nor a drive any of whose partitions
  the system runs from or names in `/etc/fstab` (`/`, `/home`, `/boot`,
  `/boot/efi`, swap, a live system's medium): a Kidux installed on a USB
  disk or an SD card is never offered as a drive;
- and the system is not a live one (`boot=live` on the kernel's command
  line): the installer's own session mounts nothing by itself.

Anything else, an encrypted volume or a type not listed, is left alone,
with a line in the journal that says why.

**Where and how.** At `/media/<name>`, the name being the filesystem's
label with `/` and control characters taken out, a leading dot too,
trimmed to 40 characters; without a label, `USB`, or `SD` for a card; a
name already taken gets ` 2`, ` 3`. Options: `nosuid,nodev,noexec,noatime`
for every type; `uid=0,gid=0,fmask=0111,dmask=0000` and UTF-8 names for
FAT, exFAT and NTFS, which is `ntfs-3g`'s (`kidux-session` depends on
`ntfs-3g`); `flush` on FAT and `sync` on exFAT, NTFS and ext, which F1
found to put a file on the drive at once; `ro` for `iso9660` and `udf`.
An ext filesystem keeps its own owners and modes. Nothing has to be
pressed to take a drive out (F8 offers it all the same): what a program
has finished writing is on the drive within the seconds F1 measured, and
the documents say to wait for the program to finish.

**How.** A udev rule, `conf/72-kidux-drives.rules`, adds
`kidux-drive@%k.service` to a block device with a filesystem
(`ENV{SYSTEMD_WANTS}`); it mounts nothing itself, since udev's programs
run in a namespace of their own and may not last. The unit is bound to
the device (`BindsTo=dev-%i.device`, `After=` the same), `Type=oneshot`
with `RemainAfterExit=yes`: `ExecStart=/usr/lib/kidux/kidux-drive mount
%I`, `ExecStop=/usr/lib/kidux/kidux-drive unmount %I`. `kidux-drive`, in
Python, reads the device's properties from udev's database, decides by
the rules above, makes the directory, mounts, and records under
`/run/kidux-drives/` which directory it made for which device; `unmount`
unmounts lazily and removes the directory. A drive pulled out stops its
unit, which is how the directory goes. What it decides, the name and the
options are functions without a machine under them, in
`kidux/drives.py` of `python3-kidux` if the launcher needs them too, or
in the program itself.

`40-kidux-children.rules` keeps its *yes* to
`udisks2.filesystem-mount`: it costs nothing, and a machine that has
udisks, a Debian with a desktop under Kidux, behaves as it did.

**Tests.**

- Unit: which devices are mounted and which are not, from tables of
  properties (a stick, a USB disk, an SD card, the system's own USB disk,
  an EFI partition, an encrypted volume, a live system); the name from a
  label, an odd label, none, a taken one; the options for each type.
- On a machine: a new session test, `45-drives.py`, with `44-purge.py`
  moved to stay last. The session machine starts with a USB controller.
  The test makes a FAT image with a file in it on the host, plugs it in
  through the monitor, and checks: it is mounted at `/media/<label>`
  within ten seconds with nobody signed in; a child signed in reads the
  file and writes another, which is in the image after the drive is
  unplugged; the directory is gone; an image of the system's own kind, an
  ext4 one with no label, gets `USB`; a second drive with the same label
  gets ` 2`. `05-doors.py` gains: a program on a drive does not run
  (`noexec`), and a page asked for a `file:` address on the drive is
  blocked.
- `tests/project` and `tests/run unit kidux-session`.

**Documents** of this step: session.md gains a section, *Drives*, and
its doors' table a row on what a drive lets a child do and what it does
not; modules.md section 2 says that a module's file window shows a drive;
layout.md the new files.

### F3 — The child is told

`kidux-launcher`.

- The launcher watches the mounts under `/media` (`Gio.UnixMountMonitor`,
  which needs neither gvfs nor udisks) and, when one appears, and once at
  the start of a session for those already there, shows a bubble of
  Kidux's own, which passes like a module's notice (section 6's words).
  Nothing is shown when a drive goes.
- If F1 found that KDE's file window does not list a drive, the KDE
  modules' restrictions directory (D104) gains a place, *USB*, that is
  `/media`, in each of Kig's, Kalzium's and Step's packages, each at its
  next version. If it lists them, nothing changes there.
- Tests: the launcher's unit tests of the bubble (a mount appearing, one
  there at the start, one outside `/media` ignored); `45-drives.py`
  photographs the bubble and, in a web module, Chromium's *Open* window
  with the drive in its side pane, for the guide
  (`tests/lib/doc-screenshots.txt`).
- Documents: launcher.md, section 2.

### F4 — The daemon: the adult's tools, and the view

`kidux-daemon`. A new interface, `org.kidux.Daemon1.Tools1`, of the
`manage` class, for the trusted screens:

- **`OpenFiles(token, display)`**: the token; `display` is the caller's
  `WAYLAND_DISPLAY`, which must match `wayland-[0-9]+` and name a socket
  in `_greetd`'s runtime directory, or `InvalidArgument`. `Busy` while a
  tool is open. Starts `kidux-files.service`, a transient unit as the
  update's is (`machine.py`), and audits `files opened`.
- **`OpenConsole(token)`**: F6.
- **`Close()`**: no token, since closing takes access away and gives
  none; allowed to the trusted screens' user alone. Stops the tool that
  is open, if any.
- **`State() → s`**: `none`, `files` or `console`.
- Signal **`Closed(tool, reason)`**: `reason` is `closed` (the program
  ended), `asked` (`Close`), `locked` (the panel was locked or its token
  died), `idle`, `attention` (the power button or Ctrl+Alt+Escape).

**The tool lives as long as the adult's unlock, and the unlock as long as
the tool.** While a tool is open, the token that opened it does not die
of age (`Tokens.expire` and `check` pass it over). `Parental1.Lock`, the
caller leaving the bus, a child's session starting or being given the
screen back, `System1.Shutdown` and `Reboot`, and the daemon's own stop
all close the tool first. A tool that closes for `idle` or `attention`
takes the token with it: the panel is locked.

**`/usr/libexec/kidux-files`**, run as root by that unit, in a mount
namespace of its own (`PrivateMounts=yes`, so that drives plugged in
later still appear):

1. takes the children from the daemon's own list, each one's Unix name
   and the name a person reads;
2. makes a tmpfs at `/run/kidux-files` with a directory for each child,
   named as a person reads it (two children of one name get ` 2`), and
   mounts on each the child's home, with the child's uid and gid mapped
   to `_greetd`'s, by F1's option;
3. puts an empty tmpfs over `/home`, so that neither `/home/.kidux`, nor
   the administrator's home, nor a child's home under its real owner is
   there;
4. makes a home for the program on a tmpfs, with its bookmarks, every
   child's folder and `/media`, and its settings (no trash, a delete that
   asks first, no thumbnails' service, what F1 found it needs);
5. drops to `_greetd` with no capability and `no_new_privs`
   (`setpriv`), `LANG` the machine's, `WAYLAND_DISPLAY` and
   the caller's display, and runs, on a session bus of its own, a labwc
   of the files' own, a program of the trusted screen's `cage`, with the
   file manager in it at `/run/kidux-files` (section 1: `cage` shows no
   program's second window).

So the file manager is not root's: it is the trusted screens' user, who
writes nowhere on the system, looking at the children's folders through
a view in which they are its own. A file it puts in a child's folder is
that child's on the disk; one copied from a child to another is the
second child's. The unit ends when the program's last window closes, and
the namespace with it.

**The file manager is the adult's alone.** `kidux-session` depends on
it and gives its program to `root:_greetd`, mode `0750`
(`dpkg-statoverride`, set in `postinst` and taken back in `postrm`), so
that no child's session starts it, by its name, by `xdg-open` or through
D-Bus; and the session's `mimeapps.list` (D107) gives `inode/directory`
to `kidux-closed`, with words of its own for a folder if F1 found that a
module asks for one.

**Tests.**

- Unit, `kidux-daemon`: the gate (`OpenFiles` without a token, with a
  child's connection, with a bad `display`); `Busy`; every way a tool
  closes and its `reason`; a token that outlives its minutes while a tool
  is open and dies with it; the audit lines. `kidux-files`'s pure parts:
  the directories' names, the bookmarks.
- On a machine, a new session test, `46-adult-files.py` (F5 completes
  it): after `OpenFiles` from the panel, a file made through the view in
  a child's folder is that child's (`stat` from outside); `/home/.kidux`
  and the administrator's home are not in the namespace
  (`nsenter` into the unit's); the unit's process is `_greetd`'s with no
  capability; `05-doors.py`: a child cannot run the file manager, and
  `xdg-open` on a folder and `FileManager1` open nothing.

**Documents**: daemon.md, a section *The adult's tools*; session.md's
doors.

### F5 — The panel: the Files page

`kidux-greeter`.

- A page **Files** in the panel, after *Modules*: a sentence, the drives
  connected now by their names (or *No drive is connected.*), and *Open
  the files* (section 6's words). `panel.py` holds its state, `view.py`
  draws it; the page fits 1280x800 (`13-every-screen-fits.py`).
- *Open the files* calls `Tools1.OpenFiles` with the greeter's own
  `WAYLAND_DISPLAY` and shows a screen of its own under the file
  manager's window: *The files are open.*, with *Close the files*, which
  calls `Tools1.Close`. On `Closed` the panel is back on the Files page,
  or, when the reason took the token (`idle`, `attention`, `locked`), on
  the screen the panel was opened from.
- **Left alone.** While a tool is open the view's own idle timer does
  not run, since the keys go to another window. `kidux-idle watch`,
  which already counts the whole screen's silence on a trusted screen to
  turn it off (session.md section 5), also calls `Tools1.Close` with the
  reason `idle` after `idle_lock_minutes` without a key or a pointer
  anywhere on the screen, when `Tools1.State` is not `none`.
- From the lock screen the panel is reached as today, and the page is
  the same: the child's session stays frozen under it.
- Tests: `panel.py`'s unit tests with the fake daemon (the page, the
  open screen, each `Closed`); `46-adult-files.py` on the machine opens
  the page in both languages, photographs the page and the file manager
  with a drive plugged in and two children (`doc-screenshots.txt`),
  copies a file from the drive to a child with the keyboard, closes the
  window and finds the panel back; left alone with
  `idle_lock_minutes` at 1, the file manager and the panel close.
- Documents: panel.md section 3, greeter.md if the screens' map shows
  the panel's pages.

### F6 — The text login

`kidux-session`, `kidux-daemon`, `kidux-greeter`.

- **`kidux-console.service`**, in `kidux-session`: `agetty` on `tty9`,
  as `getty@.service` runs it and without its condition, with
  `--timeout 120`, so that a prompt nobody answers goes away;
  `Restart=no`, `Conflicts=getty@tty9.service`, `TTYVTDisallocate=yes`,
  so that nothing typed there is left on the terminal. Before it starts,
  the keys that lead from a text console to another terminal are taken
  away, and given back when it ends, through the text terminals' keymap
  (`kidux-console-keys`, section 1); on a screen
  wider than 2000 pixels the console gets a font of 32 pixels
  (`setfont`), if F1 found it small.
- **`Tools1.OpenConsole(token)`**: the token; `Busy` while a tool is
  open. Notes the terminal in front (the seat's active session's
  `VTNr`), starts the unit, switches to terminal 9 through logind,
  **locks the panel**, since the console needs nothing of it, and audits
  `console opened`. When the unit ends, by `exit`, by the prompt's two
  minutes or by `Close`, the daemon switches back to the terminal it
  noted, wakes the input devices as after a lock (`wake_input`), emits
  `Closed("console", …)` and audits `console closed`.
- **The power button and Ctrl+Alt+Escape** (`attention.py`) with the
  console in front close it first, reason `attention`, and then do what
  they do: the screen that follows is a trusted one (D16).
- The console is the administrator's from the moment they log in: what
  they do there is audited by Debian, not by Kidux, and it stays open
  until they leave it or the power button is pressed. A child's session
  locked underneath stays frozen and counts no time.
- **The panel's row**, at the end of the *Advanced* page: *Text
  console*, its sentence and *Open* (section 6's words). If the page no
  longer fits 1280x800 with it, the row goes on the Files page, which is
  then named *Files and repair*; the programmer says which.
- Tests: the daemon's unit tests (`OpenConsole`'s gate, the terminal
  noted and gone back to, the panel locked, attention, a unit that ends
  by itself). On a machine, `47-console.py`: *Open* from the panel shows
  a login prompt on terminal 9 (`active_terminal`, a photograph); the
  administrator logs in with the keyboard and `exit` brings the sign-in
  screen back, taking keys; Alt+F7 and Alt+F8 at the prompt change
  nothing; the prompt left alone is gone after two minutes; Ctrl+Alt+
  Escape at the prompt brings the trusted screen back; from the lock
  screen, with a child's session locked, the same, and the session is
  still locked and frozen after it. `05-doors.py` keeps proving that
  Ctrl+Alt+F2 and Ctrl+Alt+F9 from a child's session and from the
  trusted screens lead nowhere.
- Documents: session.md's doors' table, the row *Extra virtual
  terminals*; daemon.md, sections 11 and *The adult's tools*; panel.md.

### F7 — The documents, and closing

Developer documents, beyond each step's own:

- `requirements.md`: 3.2, a drive plugged in is there in every module's
  file window; 3.4, the adult's files and the text login.
- `architecture.md`: D126, D127 and D128 in the decision log; *The
  security boundary*, the bullets on the terminals and on what polkit
  leaves a child; *Accounts and groups*, that the adult's files are the
  trusted screens' user's, not root's, and that the text login is the
  administrator's.
- `roadmap.md`: three lines under phase 7, ticked at the end.
- `README.md` of `docs/dev`: this plan among the plans, *built* at the
  end.
- `tests/README.md`: that the session machine has a USB controller, and
  how a test plugs a drive in.
- Each package's `debian/changelog`, in a sentence a family could read.

User documents, in English and Spanish in the same commit, written for a
parent without a technical profile (D125): what the child and the adult
do, never how it is made. Section 6 holds their first sentences.

- User guide, section 5, *Files, locking and logging out*: a USB stick
  or a card, where its files show, that there is nothing to press before
  taking it out but to wait for the module to finish saving. With the
  picture of Chromium's *Open* window.
- User guide, section 8: a new part, *Files*, with its two pictures;
  *Advanced*, the text console.
- User guide, section 11, *An administrator needs a text login*: from
  the panel first; the boot menu's way for a computer whose panel cannot
  be reached.
- `README.md` and `README.es.md`, and the website's words, only if a
  list of what Kidux does there has a place for it; nothing is added to
  the website's page otherwise.

The guide's pictures are the release run's (CLAUDE.md); the step lists
them in `doc-screenshots.txt` and writes the guide against the names.

Then the last message, for the owner, in Spanish: what was built, step
by step with its commit; what F1 found; what the owner should try by
hand (section 7); and the prompt for the designer, in English.

### F8 — A drive is taken out from the bar

`kidux-session`, `kidux-daemon`, `kidux-launcher`, `kidux-greeter`, each
at its next version. Asked for by the owner on trying the build: a drive
written at once still wants a way to be told *you may go*, as every other
computer has, and FAT is left clean by it.

**`kidux-drive take-out <device>`**, in `kidux-session`: the drive's
writing flushed (`syncfs`), then unmounted, **never lazily**: a drive in
use answers *busy*, with a status of its own, and nothing is changed. On
success the directory and the record go, as `unmount` leaves them.
`unmount`, the unit's `ExecStop`, keeps its lazy way for a drive already
pulled out. A unit of its own, `kidux-drive-out@.service`, runs it: the
daemon's own mount namespace (`ProtectSystem=strict`) is not the
system's, so the daemon unmounts nothing itself. A drive taken out stays
plugged in and is not mounted again until it is plugged in again.

**`org.kidux.Daemon1.Drives1`**, in the daemon:

- **`TakeOut(name)`**: for a child's session, of the class `Access1.Lock`
  has, and for the trusted screens. `name` is a drive's name under
  `/media`; the daemon finds its device in `/run/kidux-drives`, so that
  only a drive Kidux mounted is ever named (D27), or `InvalidArgument`.
  It starts the unit and answers when the unit has ended, as an answer
  that takes time (`Later`), so that the daemon goes on answering:
  nothing on success, `Busy` when the drive is in use, `Failed`
  otherwise. Audited as `drive taken out`, with who asked, the name and
  the outcome.

**The bar**, in `kidux-launcher`: a button with a drive's icon, drawn in
the bar's own style, at the right before the bell, there only while a
drive is mounted and whatever is on screen; a screen reader hears *USB
sticks and cards*. A tap opens a popover above it, as the bell's does,
with a row for each drive: its name and *Take out*. On success the row
goes, the button with the last of them, and a bubble says the drive can
be taken out; on `Busy` a bubble says that it is still in use (section
6's words). `Drives` (drives.py) tells of a drive that goes as of one
that comes. The button is its icon alone, so that *Lock* stays whole on
a 1280-pixel screen with a module open (`16-module-open.py`).

**The eject button GTK draws beside a drive** in a module's *Open* and
*Save* windows runs a program as the child, which fails. F8 looks at
which one (`umount` or `eject`, found through `PATH`); if a program of
Kidux's under that name, first in the session's `PATH`, can ask the
daemon for the same `TakeOut` and run the real one for anything else,
the button works as the bar's does. If it cannot be done in a few lines,
it is left, and the report says so.

**The Files page**, in `kidux-greeter`: each drive connected is a row,
its name and *Take out*, in place of the sentence that names them; with
more than three, the page scrolls its rows and still fits 1280x800. In
the file manager, the drives' own entry under *Devices*, whose eject
cannot work behind the unit's walls, is hidden if Thunar's settings can
(`hidden-devices`), the bookmark *USB sticks and cards* being the way to
them; if they cannot, it is left and the guide does not mention it.

**What the review of F1 to F7 sends back**, in the same commits or one
of their own:

- *The walls of the files' unit.* The trusted screens' user has a
  session bus and a systemd of its own (`/run/user/<uid>/bus`,
  `systemd/private`), reachable from inside the unit as it is: a command
  typed into *Open with* can ask them to start a program outside every
  wall, which outlives the files. Inside the unit, the user's runtime
  directory holds the display's socket and nothing else
  (`TemporaryFileSystem=` over it and `BindReadOnlyPaths=` of the
  socket, or what does the same). `46-adult-files.py` checks, from
  inside the unit as `_greetd`, that the bus and systemd's socket are
  not there and that the file manager still draws. If `PrivatePIDs` is
  what the journal's warning is about, the warning is quoted in the
  report and the test checks that the unit's processes are in a process
  namespace of their own.
- *A sleep.* Before the computer sleeps (the daemon's delay lock,
  power.md section 5), a tool open closes, as `locked`, and every
  adult's token dies: neither the files nor the panel are there for
  whoever opens the lid.
- *The file manager's window.* The view's directory has a name a person
  reads, *Children* in the machine's language, so that the title bar and
  the path say that and not `kidux-files`.

**Tests.** Unit: `take-out`'s three ends (done, busy, not a drive of
Kidux's); the daemon's gate for `TakeOut` (a child, a trusted screen, a
name that is not a drive, `Busy`); the launcher's button (there with a
drive, gone with the last, each answer's bubble); the panel's rows; a
sleep with a tool open. On a machine: `45-drives.py` takes a drive out
from the bar with the pointer, finds it unmounted, clean (`fsck.vfat -n`
on the image from the host) and its button gone; with a file of the
drive held open by a program, *Take out* answers that it is in use and
the drive stays; plugged in again, it is mounted again. It photographs
the bar's button with its popover for the guide. `46-adult-files.py`
takes a drive out from the Files page.

**Documents.** D129 in architecture.md's log, refining D126;
session.md's *Drives*; daemon.md, a section for `Drives1`, and section
17's walls; launcher.md's bar; panel.md. The user guide in both
languages (D125): section 5, that the drive's button in the bar takes it
out, and that waiting for the module to finish is still enough; section
8's *Files*. `requirements.md` 3.2. The roadmap's line, ticked at the
end; `docs/dev/README.md` says *built* of the whole plan again.

## 3. Packages and versions

Each at its next version at its first change, dated by `ci/hours.py
changelog-date <package>`, after reading its changelog on `origin/main`:

- `kidux-session`: the drives, the console's unit, the file manager and
  its override, `kidux-idle`.
- `kidux-daemon`: `Tools1`, `kidux-files`, attention.
- `kidux-greeter`: the Files page, the console's row, the words.
- `kidux-launcher`: the bubble.
- `kidux-common` (`python3-kidux`), if `kidux/drives.py` or words more
  than one program shows go there.
- `kidux-module-kig`, `-kalzium`, `-step`: only if F3 gives them a
  place.

`kidux-session` takes effect at a restart of the computer, which the
quick loop's machine gets after `vm push kidux-session`.

## 4. What was decided

By the owner, 2026-11-29:

- A drive mounts itself, and every user reads and writes it.
- The adult's file tool reaches the children's folders and the drives,
  and not the rest of the system: the adult password does not become a
  key to root.
- A text console opens from the panel and asks for the administrator's
  name and password; the adult password alone gives no shell.

- A drive can be taken out from the bar, by a button that is there
  while a drive is, though writing at once is kept and nothing has to be
  pressed (said on trying the build).

Taken by the plan, for the owner to overturn:

- **D126 — A drive that can be taken out mounts itself, for everyone.**
  A USB stick, a USB disk or an SD card is mounted at `/media/<its
  name>` when it is plugged in, by the system and not by a session, so
  that it is there on the sign-in screen, in every child's session and
  in the adult's files alike, read and written by all. No switch turns
  it off for a child: a family that carries files to a child's computer
  wants them reached, and a child who brings a file in could bring it by
  mail or by a web module. No child gets a file manager for it
  (requirements.md 3.2): a drive is one more place in each module's own
  *Open* and *Save* windows, and a bubble says so. A program on a drive
  does not run, and a page is never opened from one. Nothing has to be
  pressed to take a drive out (D129 offers it): a file is written to it as soon as the program
  finishes, at the price of slower writing. The computer's own disk is
  never offered, even when it is a USB disk or a card. FAT, exFAT and
  NTFS are everyone's; an ext filesystem keeps its own owners; an
  encrypted drive is left alone. The alternative, udisks with a mounter
  in each session, mounts a drive for one user and unmounts it when they
  leave, which is the opposite of what was asked.
- **D127 — The adult's files are a file manager of Debian's, run as the
  trusted screens' user over a view of the children's folders.** Opened
  from the panel, it shows each child's home, under the child's name,
  and the drives, and reads and writes them; `/home/.kidux`, the
  administrator's home and the system are not its to change. It is not
  root's: each child's home is mounted for it with the child's owner
  mapped to its own, so that what it writes belongs to the child without
  anything to mend afterwards, and a mistake in it or in the adult's
  hands costs a child's file and never the system. It lives as long as
  the adult's unlock and closes with the panel, left alone or not. A
  delete there is final: there is no trash. The file manager is closed
  to a child's session. A page of Kidux's own that copied files through
  the daemon was the alternative: more code to keep for less than a file
  manager does.
- **D128 — A text login opens from the adult panel, for the
  administrator.** The adult password opens the door, a login prompt on
  a terminal of its own; the administrator's own name and password get
  through it, as over SSH. The panel locks as the console opens, the
  prompt goes after two minutes, no key leads from the console to
  another terminal, and the power button brings the trusted screen back.
  The boot menu's `kidux.console` stays, for a computer whose panel
  cannot be reached. A terminal that was root's with the adult password
  alone was declined by the owner.
- **D129 — A drive is taken out from the bar, and nothing makes it
  necessary.** Refines D126. While a drive is mounted the child's bar
  has a button for it, whose popover takes each drive out: its writing
  flushed, the drive unmounted and left clean, and a bubble that says it
  can go. The adult has the same on the panel's Files page. A drive in
  use is not taken out, and the child is told. Writing at once stays
  (`flush`, `sync`), so that a stick pulled out without the button, as
  children will, keeps its files. Any child takes out any drive: the
  drives are everyone's (D126). The daemon does it, for a drive Kidux
  mounted and no other, through a unit in the system's own namespace.

## 5. What can go wrong

| What | What the plan does |
|---|---|
| A child's home cannot be mounted under another owner: the option, the filesystem under `/home`, a home whose files are not all the child's | F1 tries it first and stops if it cannot be done. The way back is the file manager as root with only the capabilities to read, write and own files, in the same namespace, and a pass that gives a child's files back to the child when it closes: the designer decides, not the step |
| Files in a child's home that belong to somebody else show as nobody's in the view and cannot be changed | Left so: the daemon makes every home the child's, and nothing of Kidux's writes there as another user; the view's first run on the owner's computer is in the hand tests |
| The file manager needs a desktop's services: a session bus, a settings daemon, a trash, a thumbnailer | F1 finds what it needs and gives it the least: a bus of its own for the time it runs, settings from a file. pcmanfm-qt is tried if Thunar asks for too much |
| `cage` shows a question or a progress window of the file manager's full screen, or hides the panel's *Close the files* for good | F1 looks at each window. The panel's screen is under it, not beside it; Escape and the window's own close are the ways out, and the power button always is |
| The file manager brings a terminal, a desktop's programs or a hundred packages | F1 lists what it pulls in; `kidux-session` conflicts with every terminal already; the dependency is the program, not its recommendations |
| A child starts the file manager: by `xdg-open`, by Chromium's *Show in folder* through D-Bus, by a module that runs a command | Its program is `root:_greetd` `0750`, and `05-doors.py` tries the three ways |
| A drive pulled out while a file is being written loses the file, or dirties the filesystem | Writing goes out at once (`flush` or `sync`, as F1 measured); the guide says to wait for the module to finish; FAT's dirty mark is mended by the next computer that asks, and a drive taken out from the bar (F8) is left clean |
| `sync` makes writing a large file very slow, or wears a cheap stick | F1 measures it; `flush` on FAT if it holds the five seconds' test; exFAT and NTFS with what holds it |
| The computer's own disk is offered as a drive: Kidux on a USB disk, on a card, a live system's stick | The drive is left alone when any of its partitions is one the system runs from or names, and nothing is mounted in a live system; the unit tests hold the table |
| A label that is a path, starts with a dot, or is one a drive already has | The name is made safe and numbered; unit tests |
| A drive left mounted over a suspend, a restart or a child's log-out | It is the system's, not a session's: it stays through a log-out; a restart unmounts it as any filesystem; after a suspend a drive that went meanwhile has its unit stopped by its device |
| A micro:bit, which is a FAT drive, mounts itself too | Wanted: its module will write a program to it through the same file window (roadmap, phase 4) |
| The file manager is left open and a child finds it | It closes after `idle_lock_minutes` of silence on the whole screen, with the panel; the power button closes it; a child's session cannot start while it is open without closing it |
| The token dies under a long copy | While a tool is open its token does not age; the tool's own idle rule is the limit |
| A key leads from the text console to a child's frozen session or to the lock screen | The console's keys for other terminals are taken away while it is up, and given back whatever way it ends (`ExecStopPost`); `47-console.py` presses them. If neither of F1's two ways holds, the daemon watches the seat's terminal and closes the console when it is left |
| The console's unit ends and the screen does not come back, or comes back deaf | The daemon goes back to the terminal it noted and wakes the input devices, as after a lock; the test types on the screen that comes back |
| The administrator forgets the console open | It is their login, as an SSH session is; the power button closes it. A limit on a shell left alone is not set |
| A machine with no administrator, or whose administrator's password is forgotten | The prompt goes after two minutes and the screen is back; the guide says whose password it asks for. Nothing of Kidux's sets that password |
| The session tests' machine with a USB controller changes its snapshots or a test's pictures | The controller is added to `Machine.boot` for every run; a new snapshot is made once, as for any change to the base |
| `44-purge.py` renumbered breaks what names it | `grep` for the number first: `KIDUX_VM_STOP_AFTER`, `tests/README.md`, the battery's lists |
| *Take out* says a drive may go while a program still writes to it | It is never a lazy unmount: a drive in use answers `Busy` and stays mounted; the test holds a file open and tries |
| A child takes a drive out under a sibling's, or the adult's, hands | They share one screen: whoever is at the computer is the one using the drive. A drive in use is refused |
| The drive's button pushes *Lock* off a narrow bar | It is an icon alone; `16-module-open.py` checks *Lock* whole at 1280 pixels with a drive in |
| A drive taken out is asked for again without being unplugged | It is not mounted again until it is plugged in again; the bubble says it can be taken out, and the guide says to plug it in again |
| A `umount` of Kidux's first in the session's `PATH` breaks a program that runs the real one | It hands on to the real one whatever is not a drive of Kidux's; left out if it is more than a few lines |
| The files' unit loses its display with its runtime directory hidden | Only the display's socket is bound back; `46-adult-files.py` photographs the file manager drawn |
| The other development machine has work on one of these packages | Each changelog is read on `origin/main` before its version is taken; the work starts with `git pull --rebase origin main` |
| Something is pushed, released or published before the owner's yes | Never: nothing is released as part of this plan |

## 6. The words

For a parent or a child, not a specification (D125). English here; the
Spanish beside each is the catalogue's.

**The launcher's bubble**, to the child:

- *«{name}» is connected. To open one of its files, or to save one
  there, use Open or Save in a module and choose «{name}».*
- *«{name}» está conectado. Para abrir uno de sus archivos, o guardar
  uno ahí, usa Abrir o Guardar en un módulo y elige «{name}».*

**The Files page:**

- Title: *Files* · *Archivos*
- *See each child's files, and copy them to or from a USB stick or a
  memory card: a saved game, a drawing, a project. You can also delete
  what is no longer wanted.*
- *Mira los archivos de cada niño y cópialos a una memoria USB o una
  tarjeta, o desde ellas: una partida guardada, un dibujo, un proyecto.
  También puedes borrar lo que ya no haga falta.*
- *Connected now: {names}.* · *Conectado ahora: {names}.*
- *No USB stick or card is connected.* · *No hay ninguna memoria USB ni
  tarjeta conectada.*
- *What is deleted here cannot be recovered.* · *Lo que se borra aquí no
  se puede recuperar.*
- Button: *Open the files* · *Abrir los archivos*
- While open: *The files are open. Close their window to come back
  here.* · *Los archivos están abiertos. Cierra su ventana para volver
  aquí.* Button: *Close the files* · *Cerrar los archivos*

**The text console's row:**

- *Text console* · *Consola de texto*
- *For repairs, by someone who knows Linux. It asks for the user name
  and password of the administrator, the account created when Kidux was
  installed, not the adult password. Type exit to come back.*
- *Para reparaciones, por alguien que sepa Linux. Pide el nombre y la
  contraseña del administrador, la cuenta creada al instalar Kidux, no
  la contraseña de adulto. Escribe exit para volver.*
- Button: *Open* · *Abrir*

**Taking a drive out** (F8), to the child and on the Files page:

- The bar's button, for a screen reader: *USB sticks and cards* ·
  *Memorias USB y tarjetas*
- Each row's button: *Take out* · *Sacar*
- *You can take «{name}» out now.* · *Ya puedes sacar «{name}».*
- *«{name}» is still being used. Close its files in your modules and
  try again.* · *«{name}» todavía se está usando. Cierra sus archivos
  en los módulos y prueba otra vez.*
- On the Files page, in use: *«{name}» is still being used. Close the
  files and try again.* · *«{name}» todavía se está usando. Cierra los
  archivos y prueba otra vez.*

**The guide**, section 5, to start from: *A USB stick or a camera's card
plugged into the computer is ready in a few seconds. Its files are in
the Open and Save windows of every module, under the stick's name, for
every child. When a module has finished saving, the stick can simply be
taken out.*

## 7. What the owner tries by hand

On the MacBook, after the designer's review:

- a real USB stick and a card in the reader: a saved game of Kydux
  written on another computer, opened from Kydux in a child's session;
  a file saved to the stick from a module, read on another computer;
- the stick pulled out a moment after saving, and read elsewhere; the
  stick taken out with the bar's button, and with a file of it still
  open in a module;
- the Files page: a file from the stick into the youngest child's
  folder, one from a child to another, one deleted; the children's own
  folders looked at for anything shown as nobody's;
- the text console on the MacBook's screen: that it can be read, the
  Mac's keyboard, the administrator's login, `exit`, the power button.

## 8. After it

The designer reviews the build, step by step against this plan. The
owner tries it by hand. Then, at the owner's word, one battery, the
release run, the guide's pictures committed, and `ci/push.sh
--then-publish` inside GitHub's hours.
