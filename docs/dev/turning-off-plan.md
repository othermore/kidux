# Turning off plan — never in the middle of an installation, and a way back if it happens

A computer turned off or restarted while packages are being installed can
be left with a system half changed, and one that does not start is out of
its family's reach: the boot menu's other entries ask for the recovery
password, and the recovery password is read off the adult panel, which
needs the computer started.

This plan makes Kidux wait for an installation to end before it turns the
computer off or restarts it, lets an installation finish when something
else stops it, mends at the next start one that was cut all the same, and
gives the boot a second way that asks for no password.

It follows phase-4c-plan.md's rules (section 3 there) and D93: a commit
per step, partial tests while building and never the battery, each
package at its next version at its first change and `~dev` builds of it
until the owner says yes. It is built after files-plan.md's F8, on the
same versions of the packages they share.

## 1. What happens today

Seen while files-plan.md was built, on 2026-11-29: a session test pressed
*Restart* on the sign-in screen's power question, and the test machine
came back to a kernel GRUB could not load (*invalid magic number*). The
machine was discarded; the cause was not established. A fresh test
machine runs Debian's own updates soon after it starts.

Read from the tree:

- **Turning off and restarting are immediate.** `System1.Shutdown` and
  `System1.Reboot` thaw the locked sessions and ask logind at once
  (`service.py`, `logind.power_off`, `reboot`), whoever calls: the gate
  asks nothing for them. Neither looks at `Updates.installing()`, which
  already knows when this daemon's job or Debian's daily upgrade is
  installing (D115, D124) and keeps children out meanwhile.
- **The panel's job dies with a stop.** `kidux-update.service` is a
  transient unit with no property about how it stops
  (`machine.start_update`): at a shutdown systemd sends its processes,
  apt and dpkg among them, `SIGTERM`, and `SIGKILL` ninety seconds
  later.
- **Debian's daily upgrade has its own care**: `apt-daily-upgrade.service`
  and `unattended-upgrades.service` are stopped gently by Debian's units,
  and unattended-upgrades' drop-in gives logind thirty seconds of delay,
  which wins over the fifteen of Kidux's own drop-in
  (`systemd-analyze cat-config systemd/logind.conf` on the test machine).
- **A child's session may ask logind itself**: polkit answers *yes* to
  `login1.power-off` and `login1.reboot` for `kidux-children`
  (`40-kidux-children.rules`).
- **An interrupted dpkg is mended only when an adult asks for an
  update**: `kidux-update apply`, `install` and `remove` begin with
  `dpkg --configure -a`; unattended-upgrades does the same at its next
  run. Nothing does at a start.
- **The boot has one way without a password.** `09_kidux` writes one
  unrestricted entry, *Kidux*, for the newest kernel in `/boot` that is
  not one of dpkg's leftovers (`grub_file_is_not_garbage`, as Debian's
  `10_linux`), with its initrd when there is one; every other entry, and
  the editor, ask for the recovery password (D25). `grub.cfg` names the
  kernel by its version, and is written again when a kernel's package is
  configured.

Found by step T1, on the session machine (systemd 257, APT 3.0.4,
unattended-upgrades, GRUB 2.12, OVMF), 2026-11-29, with a test package
whose postinst waits a minute and Debian's linux-image-6.16.12 from
trixie-backports installed over 6.12.118:

- **APT holds every turning off while dpkg runs.** APT takes logind's
  `shutdown` lock in `block` mode, *APT is installing or removing
  packages*, for as long as it runs dpkg, the panel's job's apt-get and
  unattended-upgrades alike, and on systemd 257 logind refuses everyone
  while one is held: a child's `PowerOff` and `Reboot` (*Access denied*;
  `CanReboot` answers `no`), the daemon's `Reboot(false)` (*Access denied
  due to active block inhibitor*), root's `systemctl reboot` over SSH
  (*Access denied*) and on a terminal (*Operation inhibited by "APT"*),
  and `systemctl reboot -i` (*Interactive authentication required*). So
  nothing asked of logind cuts dpkg. Today the daemon audits `reboot ok`
  before asking, logind refuses, the sign-in screen goes to its waiting
  screen, and after the installation the computer stays on.
- **What cuts the panel's job is a stop asked of systemd itself**,
  `systemctl start reboot.target`, which does not ask logind:
  `kidux-update.service` is stopped at once, SIGTERM to its whole control
  group, apt, dpkg and the postinst, and gone in 20 ms; the package is left
  half configured (`dpkg --audit` names it; `/var/lib/dpkg/updates` holds
  dpkg's journal); the computer starts, the sign-in screen is there, and
  nothing finishes dpkg's work until the panel's next *Install*.
- **Debian's daily upgrade is not cut so**: `apt-daily-upgrade.service`
  (`KillMode=process`) stops at once and leaves its processes running,
  and `unattended-upgrades.service`, whose stop waits for unattended-upgrades
  to end, held the shutdown 57 seconds, to the end of the package; dpkg
  whole after.
- **A kernel caught half-way.** Cut by the daemon's `Reboot`: refused, and
  installed whole. Cut by `reboot.target`, and by a power cut (`sysrq b`, a
  restart with nothing written out, as QEMU's `system_reset`): while it
  unpacks, the package is `iHR`, to be reinstalled, with
  `vmlinuz-….dpkg-new` left; while its initramfs is made, the new kernel's
  file is there and its initrd is not (`.new`, empty, or gone), the package
  `iF`; while `update-grub` runs, the initrd is whole, the package `iF`. A
  file copied to the machine three seconds before a power cut is gone
  after it. In every case `grub.cfg` still names the kernel before, which
  starts: Debian's `zz-update-grub` runs last and writes `grub.cfg` whole
  or not at all. A clean restart a second after the installation ends
  starts the new kernel. A power cut a second after it ends starts the
  kernel before all the same, from the `grub.cfg` before: GRUB reads ext4
  without replaying its journal, so after a power cut it sees the disk as
  it was last written out, until Linux mounts it; the start after that has
  the new one. `update-initramfs` keeps the initrd before as `.dpkg-bak`
  until it is done: an initrd rebuilt and cut by power a second later
  started as before.
- **No cut left a computer that does not start.** What would: a `grub.cfg`
  naming a kernel that is not whole, which `update-grub` writes only once
  the kernel is, unless another run of it comes while the kernel is half
  configured, another package's or kidux-session's own: `09_kidux` takes
  the newest kernel's file that is not dpkg's leftover, with its initrd or
  without.
- **The test machine that came back with *invalid magic number*.** That is
  GRUB's word for a kernel's file of the right size with no kernel in it
  (filled with zeros here); an empty one is *premature end of file*, one
  cut short *cannot load image*. None of T1's cuts made one, and none of
  the session tests' restarts is a power cut under an installation:
  `sessionlib.reboot` and `vm up`'s restart after taking packages are
  `systemctl reboot`, which logind refuses while dpkg runs;
  `keep_snapshot`'s power-off kills QEMU only after three minutes; `vm
  down` and the end of a run quit QEMU and delete its disk. **So T1 does
  not explain it.** What could make one is a power cut after a kernel's
  file was replaced, GRUB reading through the old view an inode whose
  blocks were since used again; that machine's restart was a clean one.
- **GRUB and a kernel it cannot load**, with a second entry, *Kidux prev*,
  for the kernel before, and `set fallback`. An empty or a zero-filled
  kernel: GRUB says why and goes on to the second entry by itself, within
  seconds, nothing pressed. `set fallback` must name the entry by its
  number, `"1"`: by its id GRUB 2.12 says *Failed to boot both default and
  fallback entries* and stops at its menu. A kernel cut short: OVMF stops
  with a *General Protection* fault on the fallback, as on the second
  entry chosen by hand after the failure in the same start; without
  `fallback`, GRUB shows its menu after the error; a new start, with Esc
  and the second line, starts. A kernel without its
  initrd loads, and panics (*VFS: Unable to mount root fs*): no fallback
  helps. At the next start one Esc in its first second shows the menu,
  and the second line starts; a further Esc on the menu asks for the
  recovery password's user name, which only a restart leaves.

What the steps take from it. T2 holds a turning off while the daemon's
job or Debian's daily upgrade installs, and also while logind holds a
block on shutdown, an apt run by hand among them, which logind would
refuse anyway. T3 keeps a stop asked of systemd itself from cutting the
job: `KillMode=mixed`, `TimeoutStopSec=900` and the script letting its
step end; logind's block is APT's own while dpkg runs, which already
refuses a child's own `PowerOff`, and the script takes one for its own
`dpkg --configure -a`. T4 sets `fallback` by number, which turns an empty
or a zero-filled kernel into a second's delay, and chooses for *Kidux*
only a whole kernel; the guide says to press Esc once.

## 2. Steps

| Step | What | Size |
|---|---|---|
| T1 | Found on the machine first: an installation cut by a restart and by a power cut, a kernel caught half-way, what logind's inhibitors hold, what GRUB does with a kernel it cannot load | M |
| T2 | The daemon waits: turning off and restarting are held until nothing installs, and the screens say so | M |
| T3 | The panel's job ends by itself when it is stopped, and holds logind's own turning off meanwhile | S |
| T4 | A start after a cut: dpkg mended before any child signs in, and a second boot entry without a password | M |
| T5 | The documents, in both languages, and closing | S |

T1 decides the others' details and is done first; nothing is committed
before it but this plan.
T1 to T5 are built.

### T1 — Found on the machine first

On the machine left up (`tests/run vm up 11`), as root. Each finding goes
into section 1 in place of *to be confirmed*. A machine broken by a probe
is made again (`vm down`, `vm up`); what broke it is the finding.

1. *The panel's job cut by a restart.* The tests' own update
   (`kidux-as canary`) with a `postinst` that waits a minute; `kidux-as
   apply-updates`, and half-way `System1.Reboot` (`busctl`). Noted: what
   the journal says systemd did to `kidux-update.service`, apt and dpkg;
   after the start, `dpkg --audit`, the package's state, and whether the
   sign-in screen is there.
2. *Debian's daily upgrade cut by a restart.* The same update waiting,
   `systemctl start apt-daily-upgrade.service`, and half-way
   `System1.Reboot`. Noted: how long the shutdown waits and for which
   unit, and dpkg's state after.
3. *A kernel caught half-way.* Another kernel's package of Debian's
   installed with apt (`linux-image-…`, a real minute of work), three
   times from a snapshot, each cut at a different moment: while it
   unpacks, while its initramfs is made, while `update-grub` runs. Each
   cut once by `System1.Reboot` and once by QEMU's `system_reset`, which
   is a power cut. Noted each time: what `grub.cfg` names, what is in
   `/boot`, whether the *Kidux* entry starts, and what GRUB or the
   kernel says when it does not. Whether *invalid magic number* is among
   them, and from what. How the session tests' own machine is restarted
   and stopped (`sessionlib`, `vm up`'s restart after taking packages),
   and whether any of it is a power cut under an installation.
4. *What an inhibitor holds.* With `systemd-inhibit --what=shutdown
   --mode=block sleep 300` running: logind's `PowerOff(false)` and
   `Reboot(false)` from a child (`kidux-as`), from root over D-Bus as
   the daemon calls them, and `systemctl reboot` as root. Noted: who is
   refused and who goes through, on systemd 257.
5. *GRUB and a kernel it cannot load.* A second `menuentry`, written by
   hand into a copy of `09_kidux`'s output, for the kernel before, and
   `set fallback=` naming it; the first entry's kernel file replaced by
   an empty one and then by one cut short. Noted: whether GRUB, with its
   menu hidden, goes on to the second by itself, and what the screen
   shows meanwhile. With a kernel that loads and then stops for want of
   its initrd: what the screen shows, and that Esc at the next start
   reaches the menu.

The step **stops, and the designer is told**, if an installation is found
broken by something other than being cut (points 1 to 3), since the rest
of the plan mends cuts.

### T2 — The daemon waits

`kidux-daemon`, `kidux-greeter`, `kidux-common`.

**`System1.Shutdown` and `System1.Reboot`**, while `Updates.installing()`
is true (this daemon's job, Debian's daily upgrade, or systemd not
answering about it, D124): nothing is asked of logind yet. The daemon
keeps the action as *pending*, emits `PowerPending(action)`, audits
`shutdown held` or `reboot held`, and asks logind when nothing installs
any more: at the end of its own job (`UpdateFinished`), and for Debian's
daily upgrade by asking systemd about it every two seconds while an
action is pending. A second call while one is pending replaces it. With
nothing installing, both are as today.

- **`System1.PowerState() → (s action, b held)`**: `("", false)` when
  nothing is pending; for a screen that starts while one is.
- **`System1.CancelPower()`**: the pending action forgotten; for the
  trusted screens and for the caller's own session, as `Shutdown` is.
  Audited.
- No time limit: an installation that never ends keeps the screen
  waiting, with *Cancel* on it, and the computer's own button held down
  remains, as it always does.

**The screens.** The sign-in screen's and the lock screen's *turning
off* screen, when the daemon answers that the action is held, says so
(section 6's words) and offers *Cancel*; it asks `PowerState` once a
second and goes on to the usual *turning off* when the daemon answers
that nothing is held, and only then: while the daemon cannot be asked, as
while an update of Kidux's own restarts it, the screen stays. A sign-in
screen or a lock screen that starts while an action is held shows the
held screen first. The panel's *Restart now* follows the same screen; its
*Install* starts the job, and turns nothing off. A child's *Turn off* is
the lock screen's already.

**Tests.** Unit, daemon: `Shutdown` and `Reboot` while a job runs are
held and go through at `UpdateFinished`, whatever its outcome; while
Debian's daily upgrade runs, held until it is seen ended; while systemd
does not answer, held; `CancelPower`; a second call replacing the first;
with nothing installing, at once. Greeter, in the sign-in flow, the lock
flow and the panel: the held screen, its *Cancel*, its end, the screen
kept while the daemon cannot be asked, and a screen that starts while an
action is held. On a machine, `12-updates.py` gains: *Restart* asked on
the sign-in screen while the tests' slow update installs shows the held
screen (a photograph for the guide, the pointer in a corner), which stays
when the daemon is restarted meanwhile, the restart still held; the
machine restarts by itself when the update ends, and after the start the
package is installed whole (`dpkg --audit` says nothing).

### T3 — The panel's job is not cut

`kidux-daemon`.

- `kidux-update.service` stops as Debian's `apt-daily-upgrade.service`
  does: a stop asked while it installs waits for the job to end by
  itself, up to fifteen minutes, and only then kills it, by the unit's
  properties T1 found to do it (`KillMode=`, `TimeoutStopSec=900`, the
  script holding `SIGTERM` off itself and what it runs). So a restart
  asked some other way, `sudo reboot` over SSH or the text console's,
  waits for dpkg too.
- While the job installs it holds logind's `shutdown` in `block` mode
  (`systemd-inhibit`, or logind's `Inhibit` from the daemon), so that a
  child's session that asks logind itself is refused, if T1 found that
  it is. The daemon's own call comes after the job, when the lock is
  gone.
- Tests: unit, the properties the unit is started with. On a machine,
  in `12-updates.py`: `systemctl reboot` as root while the slow update
  installs ends with the package whole after the start; a child's own
  `PowerOff` meanwhile is refused.

### T4 — A start after a cut

`kidux-daemon`, `kidux-session`.

**dpkg mended before a child signs in.** When the daemon starts and dpkg
has work left half done (`dpkg --audit` says something, or
`/var/lib/dpkg/updates` holds a file), it runs a job of its own,
`kidux-update mend`: `dpkg --configure -a`, then `apt-get -f install`
with the lock's wait and without the network's lists. It is a job like
the others: `CheckAccess` answers `updating` while it runs, the sign-in
screen holds a child on its waiting screen, and the audit says `mend
started` and how it ended. One that fails is left for the panel's
*Install*, which says why.

**A second way to start.** `09_kidux` writes, after *Kidux*, a second
unrestricted entry for the kernel before the newest, when `/boot` has
one, with the id `kidux-previous` and a name a person reads (section
6's words), and `kidux.boot` on its line too. If T1 found that GRUB goes
on by itself from an entry it cannot load, `set fallback=kidux-previous`
goes with it, so that a kernel's file cut short costs nothing but a
second. A kernel is chosen for *Kidux* only when it is whole as far as
`update-grub` can tell: not one of dpkg's leftovers, as today, and with
its initrd when any other kernel in `/boot` has one. The menu, reached
with Esc as today, shows both; the editor and Debian's entries still ask
for the recovery password.

**Tests.** Unit, `kidux-session`: `09_kidux`'s output from a `/boot` of
the test's own with one kernel, two, a newest without its initrd or with
an empty one, a leftover of dpkg's. Unit, daemon: the mend job started at
a start with dpkg half done, and not otherwise, nor while logind holds a
block on shutdown. On a machine: `14-grub-and-splash.py` finds both
entries unrestricted and the editor still closed; with the newest
kernel's file emptied by the test, the machine starts all the same, from
the second entry, by GRUB's fallback; a package left unpacked by the test
(`dpkg --unpack`) is configured after a restart of the daemon, a child
waiting meanwhile; and a package whose installation the test cuts while
it unpacks, left to be reinstalled, is reinstalled after a restart of the
daemon.

### T5 — The documents, and closing

- `docs/dev/daemon.md`, section 13 and `System1`; `docs/dev/session.md`,
  the GRUB section and the doors' table (a second entry is no door: it
  is the same system); `docs/dev/architecture.md`, D130 and D131;
  `docs/dev/roadmap.md`, two lines under phase 7; `docs/dev/README.md`,
  this plan *built*; `tests/README.md` for the tests' slow update.
- User guide, both languages in the same commit, for a parent (D125):
  section 10, that a computer asked to turn off during an update
  finishes it first and turns off by itself; section 11, *Kidux does
  not start*: Esc while it starts, and the second line of the menu, with
  no password.
- Each package's `debian/changelog`, in a sentence a family could read.

Then the last message, for the owner, in Spanish: what was built, step
by step with its commit; what T1 found, and what it says of the test
machine that did not start; and the prompt for the designer, in English.

## 3. Packages and versions

Each at its next version at its first change, or at the version
files-plan.md already gave it in this work, dated by `ci/hours.py
changelog-date <package>` after reading its changelog on `origin/main`:
`kidux-daemon`, `kidux-greeter`, `kidux-common`, `kidux-session`.
`tests/lib/seed/tools/kidux-as` is the tests' own.

## 4. What was decided

By the owner, 2026-11-29: a restart in the middle of an update can leave
a computer out of reach, and it is mended now, with files-plan.md's
work.

Taken by the plan, for the owner to overturn:

- **D130 — The computer is not turned off or restarted while packages
  are being installed.** Asked to, it finishes the installation first
  and then does it by itself; the screen says so and offers to cancel.
  No time limit: the button held down is always there. The panel's own
  job, stopped by anything else, is let finish, for up to fifteen
  minutes. Closing the lid is left alone: a computer asleep goes on
  where it was. A battery that runs out and a plug pulled are what
  nothing can hold, and D131 is for them.
- **D131 — A computer cut in the middle of an installation mends itself
  at its next start, and has a second way to start that asks for no
  password.** The daemon finishes what dpkg left half done before any
  child signs in. The boot menu's *Kidux* is joined by the same system
  on the kernel before, unrestricted as it is, since it opens nothing
  the first does not; the editor and every other entry keep the
  recovery password (D25), which a family can only read from a computer
  that has started.

## 5. What can go wrong

| What | What the plan does |
|---|---|
| The test machine's fault was not a cut installation | T1 looks for it first, and stops if an installation breaks some other way |
| An installation never ends, and the computer never turns off | The screen says what it waits for and offers *Cancel*; the button held down turns it off, and T4 mends the next start |
| The daemon is restarted by the very update it waits for, and forgets the pending action | The action is kept where the job's state is (`/run/kidux`), and read again as the job is (`resume`); a unit test restarts the daemon half-way |
| systemd does not answer about Debian's daily upgrade, and the action is held for ever | As D124: no answer is *may be installing*; the next answer lets it through; *Cancel* is there |
| The job, immune to `SIGTERM`, holds every shutdown for fifteen minutes when apt hangs on the network | Its downloads have apt's own timeouts; fifteen minutes is Debian's own figure for its daily upgrade |
| A block on logind's shutdown also stops the daemon's own call, or root's | T1 finds who is held on systemd 257; the daemon asks after the job, when the lock is gone |
| `kidux-update mend` runs at every start on a machine whose dpkg cannot be mended | It runs once per start, says how it ended in the audit, and children are held only while it runs |
| The second entry starts a kernel whose modules an update has removed | It is written only for a kernel whose files `/boot` and `/lib/modules` still hold; apt keeps the kernel before the newest |
| `set fallback` hides a broken newest kernel from the family for months | The daemon says in its journal and in the audit which entry started the computer (`kidux.boot` carries the entry's id); the panel's System page saying so is the roadmap's *updates that announce themselves* |
| A probe of T1 breaks the test machine | Expected: it is made again, and a snapshot is taken before each cut |
| Something is pushed, released or published before the owner's yes | Never: nothing is released as part of this plan |

## 6. The words

For a parent or a child (D125). English here; the Spanish beside each is
the catalogue's.

- *The computer is finishing an update. It will turn off by itself when
  it is done. Please leave it plugged in.* · *El ordenador está
  terminando una actualización. Se apagará solo cuando acabe. Déjalo
  enchufado.*
- *The computer is finishing an update. It will restart by itself when
  it is done. Please leave it plugged in.* · *El ordenador está
  terminando una actualización. Se reiniciará solo cuando acabe. Déjalo
  enchufado.*
- The second boot entry: *Kidux (the version before)* · the same in the
  boot menu's one language, which is English.

## 7. What the owner tries by hand

On the MacBook, after the designer's review: *Install* on the System
page with an update waiting, and the power button's *Turn off* half-way;
Esc at a start, and the second line of the menu.

## 8. After it

The designer reviews the build. It is released with files-plan.md's
work, at the owner's word.
