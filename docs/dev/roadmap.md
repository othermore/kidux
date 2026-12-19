# Roadmap

Phases in order of priority, no fixed dates. Phase 3 is built before phase 2
(D31): the first family machine, the development MacBook, gets Kidux from the
package archive, and the VMs stand in for the ISO until it exists, so the
module framework and GCompris come first and the ISO waits for as long as it
can. Each phase assumes what it builds on is reasonably stable.

## Phase 0 — Infrastructure (complete)
- [x] Requirements and roadmap.
- [x] GitHub repository.
- [x] Project conventions (`CLAUDE.md`): English code and dev docs, bilingual public
      docs, i18n as a launch requirement.
- [x] Architecture and decision log (`docs/dev/architecture.md`).
- [x] Debian 13 installed on the MacBook Pro 15" (2015) development server.
- [x] Stable SSH access from the Mac; VS Code Remote-SSH working.
- [x] Claude Code on the server, authenticated with the existing subscription.
- [x] Public product name: **Kidux**, from *kid* + *tux* (see D19).

## Phase 1 — Base system, access control and i18n foundation
- [x] Packaging skeleton and signed apt repository: local on the LAN first, GitHub
      Pages from phase 2.
- [x] `kidux-common`: shared Python library, state format, i18n bootstrap, avatars.
- [x] `kidux-daemon`: privileged D-Bus service with polkit; adult password, child
      accounts, audit log.
- [x] Access control in the daemon: unlimited, daily-limit and adult-authorised modes;
      time accounting that survives a reboot; warnings, then a lock that freezes a
      session instead of ending it.
- [x] `kidux-session`: `greetd` + `cage`, session wrapper, locker unit, and kiosk
      hardening (VTs, SysRq, Ctrl+Alt+Del, GRUB password, polkit rules, ptrace).
- [x] Sign-in screen and lock screen, both running outside any child's session; the
      power button always reaches the lock screen.
- [x] Adult panel and first-run wizard: children, access modes, module switches,
      "Update" action.
- [x] `kidux-launcher`: the child's screen, remaining time, Lock and Log out.
- [x] i18n CI checks: no untranslated `es.po` strings, content trees in parity.

## Phase 2 — First installable image (phase-2-plan.md)
- [x] The image's recipe in `image/` and `ci/build-image.sh`: a hybrid ISO
      (UEFI with Secure Boot, and BIOS) built without root on the release
      machine, from trixie and Kidux's archive, reproducible, booting to
      the installer (D116; image.md).
- [x] Calamares with Kidux's branding, in Spanish and English, the layout
      with a separate `/home`, the non-free firmware in (D74): the package
      `kidux-installer`.
- [x] The install test, `tests/run install`: the ISO installs by keyboard
      under UEFI and BIOS, the installed machine passes its first start,
      and the image and the installed machine start under Secure Boot.
- [x] The image built and tested in the battery and the release, published
      at `https://iso.kidux.org` after the public archive, with the user
      guide, the README and the website offering it.
- [x] Ready-made images to try Kidux in an emulator, from the install
      test's disk, with a page that says how to run one on Windows, Linux
      and macOS (`docs/en/try.md`).
- [x] Test machines and trial images counted apart on the usage page by
      their identifiers (D117).
- [ ] After them: "Reinstall, keep my data", and the live session as the
      kiosk itself (6).
- [ ] Install on the development MacBook and on at least one old BIOS-only PC.
- [x] The package archive's stable suite published at `https://apt.kidux.org`,
      a web hosting of the project's own whose logs count the machines that
      follow it, signed with a key of its own, which the user guide's
      installation on Debian fetches from (D2, D81, D82, D109;
      apt-archive-plan.md).

## Phase 3 — Module framework
- [x] Module manifest format and `kidux-module-*` packaging template.
- [x] Enable and disable per module and per child through the daemon; launch
      under `systemd-run` scopes, the child's home shared by every module.
- [x] Several modules at once, and the launcher's bar.
- [x] Install and remove modules from the panel through the daemon.
- [x] `kidux-webapps`: local static server + Chromium application window per module.
- [x] Reference module `kidux-module-hello` end to end.
- [x] First real module with zero own content: GCompris.
- [ ] **Children start using the MacBook daily** with the kiosk and GCompris; from
      here on every phase is dogfooded at home.
- [x] Every module closes from the launcher's bar: asked first, forced only after
      a question (D45).
- [x] Modules on offer named and described in the machine's language before they
      are installed, from their packages' control fields (D47).
- [x] GCompris's description says it needs the internet (D48).
- [x] One display scale for every screen, automatic until an adult chooses one,
      in finer steps; a larger screen is more space (D49, D53).
- [x] The adult sets a child's time left for today, zero included (D50).
- [x] *Advanced* settings on the panel's System page, Chromium's flags for a
      machine's graphics first (D51, D52).
- [x] Windows as a setting of the child: modules that can be moved, resized, put
      fullscreen and opened several at once; a module may require it (D46).
- [x] The quick loop: a change tried in minutes on a machine that already runs
      Kidux, the whole battery for the end of a step (test-battery-plan.md, B7).
- [x] A child's time on the days of the week an adult ticks (D54).
- [x] Modules say who they are for: an age range, and the modules best done first
      (D55).
- [x] `labwc` as the child's compositor, XWayland on, an X11
      stand-in module in the tests, the whole sizes marked as preferred (D58, D59).
- [x] With windows on, every window on one desk, in `labwc`'s frame with its
      buttons, and the bar as the taskbar (D57).
- [x] A laptop's keys for its screen, keyboard light and sound, the corner of
      the child's screen showing them and the battery, the lid powering the
      panel off, and the bar saying the keys (D61, D64).
- [x] The network page of the panel, the versions shown, Chromium in the
      child's language, and the trusted screens' keys and lid (D61, D62).
- [x] The second hand test's findings: the keyboard light writable, the
      corner on every screen and answering at once, the network page in a
      second, the scale on every start, Alt+Tab written on Home (3.24).
- [x] What does not fit scrolls, and shows it, on every screen (D63).
- [x] The third hand test's findings: a laptop's keys on the trusted screens,
      the scale when the panel closes, the bar's room for the modules, and
      Alt+Tab going round with the bar (3.27, D64).
- [x] Every screen tested and photographed in Spanish and in English, each
      document showing its own language's pictures (3.28, D65).
- [x] Alt+Tab round the modules in the bar's order, Home out of it (3.29, D66).
- [x] A session left alone locks itself, the screen turns off, the lid locks;
      the minutes are the adult's to set (3.30, D67).

## Phase 4 — Content modules
- [x] A program that is not in trixie built at development time in a machine of
      its own, published as a tarball, and packaged from it (4.1, D68).
- [x] The test modules named `[Test]`, and out of the user guide (4.2, D70).
- [x] Typing: tuxtype (4.3); own course later.
- [x] Scratch: the official editor served locally, and TurboWarp beside it for a
      slower computer; the child's projects saved and opened as files (4.4, 4.5, D69).
- [x] ScratchJr, from the community desktop port, and Blockly Games (4.6, 4.7, D69).
- [ ] micro:bit: MakeCode and micro:bit Python Editor static builds served locally,
      guided projects, WebUSB/USB access for the child user.
- [x] BASIC: wwwBASIC in an editor of Kidux's own, with its guide beside
      it (phase-4b-plan.md 4.10, 4.11, D84).
- [x] Offer wwwBASIC the fixes in kidux-module-basic's `patches/` (D88):
      the SLEEP fix, from the owner's fork, `github.com/othermore/wwwbasic`,
      is accepted upstream.
- [x] kidux-module-basic built from wwwBASIC as published, at the commit
      that holds the SLEEP fix, with no patch of Kidux's left (D111).
- [x] Tux Typing's lessons: twelve of Kidux's own, in Spanish and English,
      in a theme of Tux Typing's for each language, with the Spanish
      keyboard's ñ; and a module ended by force killed five seconds on
      (D112).
- [x] Tux Typing built by Kidux, kidux-tuxtype, with patches for keyboards
      other than the US one: the ñ keeps its finger, the dead key of an
      accent is no error, the practice's keyboard labels the keys of the
      exercise alone; two lessons of the accented vowels at the end of the
      Spanish course, and Spanish word lists of Kidux's own for the games
      (tuxtype-plan.md, D113).
- [ ] Offer Tux4Kids the patches in kidux-tuxtype's `patches/` (D113),
      once the owner has looked at them.
- [x] A web module that is a door to one website on the internet, held to
      that site's hosts (4.12, D85).
- [x] CodeCombat, a door to codecombat.com, nothing of it shipped, not
      connected with CodeCombat (4.13, D86).
- [x] Wikipedia, a door to the encyclopedia (4.14, D87).
- [x] Settings an adult gives a module for each child, BASIC's *Type it in
      for me* the first (4.16, D90); CodeCombat signed in by itself (4.17,
      D91); Back and Forward on Wikipedia (4.18); the pointer's speed and
      the touchpad's scroll on the panel (4.19; phase-4c-plan.md).
- [x] Mail: Thunderbird as a module, with the account an adult gives on
      the panel, locked down by its policies (4.22, D95); Gmail as a door
      to the website, the way for a Family Link account, with the child's
      address filled in (4.23, D96); and the keyboard's light off with the
      lid and with a screen left alone, back as it was (4.24, D97); and a
      module's notices as a bubble in the child's screen (4.26, D98;
      phase-4d-plan.md).
- [x] The Modules page stays where the adult had scrolled it when Remove
      asks, with the question in view, and a module that is only a folder,
      with no package behind it, says so and is removed as a folder
      (phase-4e-plan.md 4.27, D101).
- [x] Photography: a guide to taking photographs with a real camera, in
      thirty chapters, the Olympus XZ-2 as its example, with free
      photographs of each effect and drawings of the camera's screen
      (phase-4e-plan.md 4.28 to 4.34, D102).
- [x] Science and maths: Kig, Kalzium and Step from trixie, each its own
      module, and Simulations, PhET's historical simulations under
      CC BY 4.0, served on the computer in a page of Kidux's own, chosen
      for ages six to fourteen (4.27 to 4.30, phase-4f-plan.md; D104,
      D105).
- [x] A module with a guide beside it: lessons of Kidux's own in a pane
      of the launcher's on the right, which folds to a rail, follows the
      module on screen, and, for a child with windows, stays while one
      with a guide is open, with a drop-down and a pin (4.33, 4.34,
      D106); Kig's, Step's and Kalzium's guides, with missions, files of
      the program's half done, copied into the child's Documents (4.35
      to 4.37); and a link out of a module answered with a bubble, opening
      nothing (4.38, D107; phase-4g-plan.md).
- [x] Kydux, the Kidux family's own game, as a door to its website, its
      counting open and kidux.org closed (4.41, D120; phase-4h-plan.md).
- [x] Expedition Code as a door to its website, with its backend and
      fonts and without YouTube or its counting, and a font of emoji for
      its avatars (4.42, D121, D122).
- [x] Kydux first in the README and the user guide, with a link to the
      game at the top of every page, and the doors to other people's
      coding games last (4.43).
- [x] Kydux's own part of the website, a link to it in the footer, and
      the doors to other people's coding games in one line (4.44).
- [ ] A file that is not a web page, a plain text file for one, that a
      program asks the desktop to open: `xdg-open` in a child's session
      finds no default for it and falls back on `run-mailcap`, which
      starts an editor with no window to show it in, such as vim. Nothing
      a child's module does opens one today; the session should answer
      it as it answers a link (D107), with words of its own.

## Phase 5 — AI learning module
- [ ] `kidux-ai-gateway`: adult-held credentials, guardrails, logging visible to
      adults.
- [ ] Guided projects in which the child builds and uses simple agents safely.

## Phase 6 — Python module
- [ ] Course design: turtle graphics, Pygame Zero games, micro:bit.
- [ ] Progressive projects with automatic checking and feedback in Thonny.

## Phase 7 — Public release 1.0
- [ ] Upgrade tooling: unattended security updates, panel-driven feature updates,
      tested reinstall-keeping-data.
- [x] The daily unattended upgrade fenced as the panel's install is: it
      does not start under a child's session, no child signs in while it
      runs, and a skipped run is made up when the last child logs out
      (updates-plan.md, D115).
- [x] An update that restarts systemd followed to its end, instead of
      reported as stopped while it still runs (update-watch-plan.md,
      D124).
- [ ] Updates that announce themselves: the sign-in screen and the adult
      panel say when updates wait, and when one has been installed and
      needs a restart, without the adult having to look for them; the
      machine looks by itself.
- [x] A USB stick or a card mounts itself for everyone, in every
      module's Open and Save windows, and the child is told (files-plan.md,
      D126).
- [x] The adult's files: the children's folders and the drives in a file
      manager opened from the panel (files-plan.md, D127).
- [x] A text console for the administrator, opened from the panel
      (files-plan.md, D128).
- [x] A drive taken out from the bar, the panel's Files page or a
      module's file window, and left clean (files-plan.md, D129).
- [x] The computer never turned off or restarted in the middle of an
      installation, and the panel's job not cut by a stop
      (turning-off-plan.md, D130).
- [x] A start after a cut: dpkg mended before a child signs in, and a
      second boot entry with no password (turning-off-plan.md, D131).
- [ ] Tests on 3+ machines with different hardware (UEFI, BIOS, low RAM).
- [ ] The user guide complete in every language, with final screenshots.
- [x] Public name and visual identity (`branding/`).
- [x] The website (`site/`, website.md).
- [x] The website counts its visits, once the visitor says yes (D83).
- [x] The website counts every visit: Google's consent mode with a card a
      visitor cannot miss, and GoatCounter beside it to compare (D94).
- [x] A module's complaints reach the journal under its own name,
      `kidux-module-<id>` (launcher.md).
- [x] The daemon answers quietly a caller that left before it was asked who
      it is, as a session ending does, instead of logging a traceback.
- [x] Its download page: `download` in `site/site.toml`, the installer at
      `iso.kidux.org` (D116).
- [x] A Plymouth splash screen with Kidux's logo for the installed system.
- [ ] A themed GRUB menu for the ISO, in the project's visual identity.

## Phase 8 — Future (not planned in detail)
- [ ] Graded web browsing module (Firefox ESR policies).
- [ ] Linux system administration module.
- [ ] Debian 14 "forky" upgrade path.
- [x] French, the third language, translated and kept by a volunteer
      (french-plan.md, D132).
