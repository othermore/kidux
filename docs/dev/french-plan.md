# French plan — a third language, from a volunteer's translation to a release

Kidux speaks Spanish and English. A volunteer, Arnaud Duplessier, has
translated all of it into French (pull request 2): the catalogues of the
interface and of every module, the README, the user guide and the
modules' pages, the lessons of seven modules and a typing course for the
AZERTY keyboard. It is merged into `main` as he wrote it, by a merge
commit that keeps his commits.

A translation is not yet a language Kidux ships: nothing has tried it on
the test machines, its packages have the versions the archive already
holds, its documents show the English pictures, and the image, the trial
images and the website do not know it. This plan does that part, and
releases it.

It follows phase-4c-plan.md's rules (section 3 there) and D93: a commit
per step, partial tests while building and never the battery, each
package at its next version at its first change and `~dev` builds of it
until the release.

## 1. What is there

Read on 2026-12-14, in the pull request at `d0b9ebc`, whose base is
`main` at `0ab002d`.

- **What the merge brings.** `fr_FR.UTF-8` in
  `kidux-base/locale/locales`; *Français* in the panel's languages with
  three keyboards, France (`fr`), Belgium (`be`) and Canada (`ca`);
  `packages/kidux-common/po/fr.po` and a `po/fr.po` for each of the
  twenty modules, with their `XB-Kidux-Name-fr` and `-Description-fr`;
  `content/fr/` for Hello, Hello web, Kalzium, Kig, Step, BASIC and
  Photography; Tux Typing's French course, `lessons/fr.toml`,
  `keyboard-fr.lst` and seven word lists; the 51 simulations' French
  titles; `README.fr.md` and `docs/fr/`, the same files as `docs/en/`.
  The adult is addressed as *tu*, as the child is, as Spanish does.
- **Packages it touches**, none with its version changed: `kidux-base`,
  `kidux-common`, `kidux-greeter`, and the modules basic, blockly-games,
  codecombat, expedition-code, gcompris, gmail, hello, hello-web,
  kalzium, kig, kydux, mail, photography, scratch, scratchjr,
  simulations, step, turbowarp, tuxtype and wikipedia.
- **What its author tried**, on the trial image in VirtualBox with the
  pull request's packages: the sign-in screen, the bar, the lock screen,
  every page of the panel, a child made in French, Tux Typing's first
  lessons, the simulations' titles, Step's and Kig's missions and the
  lessons he opened. Every label fitted. **Not confirmed: Tux Typing's
  lesson 15, the circumflex**, which did not work from a Mac's Canadian
  keyboard through VirtualBox; it is built as the Spanish lesson of the
  acute accent is, the dead key and then the vowel.
- **What he found beside it**: Scratch leaves *Load from your computer*
  in English in every language, and the Spanish guide names it in
  Spanish; TurboWarp's file menu says *Save as…*, and the English page
  names *Save to your computer*.
- **The tests know two languages by name.** `tests/lib/sessionlib.py`
  has `LANGUAGES` for `es` and `en`, each with its words, its ports and
  its machine's number, and types through `SPANISH_KEYS` and
  `KEY_NAMES`, which are keys by their place: a machine whose keyboard
  is AZERTY needs its own. `tests/lib/session-vm.py` runs every test in
  Spanish and, in another language, those that say `EVERY_LANGUAGE =
  True`. Sixteen session tests carry words by language.
  `tests/lib/install-vm.py` installs from the image by UEFI and by BIOS
  in Spanish and by UEFI in English. `ci/test-release.sh` has the
  stages `session` and `session-en`, copies the pictures `for language
  in es en`, and `ci/build-trial-image.py` makes `es` and `en`.
  `tests/project/docs.sh` takes every folder of `docs/` as a language,
  but two of its loops still say `en es`.
- **A keyboard is chosen among its language's few, and a child's
  follows his language.** The first start's keyboard page and the
  panel's System page offer the keyboards `KEYBOARDS`
  (`kidux_greeter/panel.py`) lists for the language: Spain's and Latin
  America's for Spanish, the United States' and the United Kingdom's for
  English, and with the merge France's, Belgium's and Canada's for
  French. A new child gets the computer's keyboard when his language is
  the computer's, and his language's first otherwise; a change of his
  language on his page changes his keyboard to the new language's first.
  A family whose computer speaks Spanish and has an English keyboard
  cannot say so, and a French child on a Spanish computer types as on a
  French keyboard, which the computer does not have. The daemon would
  take any keyboard: a keyboard is any name of a layout
  (`children.py`, `KEYBOARD`, which lets a `:` through), given to the
  session and to the trusted screens as `XKB_DEFAULT_LAYOUT`
  (`kidux_greeter/flow.py`, `kidux-session/lib/greeter-session`); a
  variant of a layout, Switzerland's French or the United States'
  international, has no way in. xkeyboard-config, which Debian installs,
  lists 99 layouts and 491 variants in
  `/usr/share/X11/xkb/rules/evdev.xml`, with their names translated in
  its own catalogue, `xkeyboard-config`, into Spanish and French among
  others.
- **The image and the site.** `image/grub/grub.cfg` offers *Instalar
  Kidux* and *Install Kidux*, and each again under safe graphics.
  `ci/publish-image.sh` names the release's files, the two trial images
  among them. `ci/build-site.py` takes every `site/<language>.toml` as a
  language and refuses one without its pictures in
  `docs/images/<language>/`; `site/en.toml` is 277 lines.
- **The French documents show the English pictures**: 104 references to
  `images/en/`, there being no `docs/images/fr/`.

## 2. Steps

| Step | What | Size |
|---|---|---|
| L1 | The merge's packages at their next versions, and the catalogues in step | S |
| L2 | The test machine in French: an AZERTY keyboard typed, the session tests of every language, the typing course | L |
| L3 | The battery, the release and the guide's pictures take the third language | M |
| L4 | The image's boot menu, its installation and the trial image in French | M |
| L5 | The computer's keyboard, any of them | M |
| L6 | The website in French, merged after the release | S |
| L7 | The documents, D132 and D133, and closing | M |

L2 is done before the others: what it finds decides whether French is
ready to ship.

### L1 — Versions, and the catalogues in step

Every package of section 1's list.

- Each at its next version, in `debian/changelog` and, for a module, in
  `module.toml`: dated by `ci/hours.py changelog-date <package>` after
  reading its changelog on `origin/main`, in a sentence a family could
  read, *Kidux speaks French*, or for a module what French it gained: its
  name and description, its lessons, its typing course. A module built
  from a tarball keeps the tarball's version and gains its next packaging
  number, as `15.4.0.1`.
- `ci/i18n-extract.sh` and `tests/project/module-fields.py --update`
  leave the tree as it is: a difference is a finding, mended here.

Tests: `tests/run unit` for every package touched, `tests/run project`.

### L2 — The test machine in French

`tests/`, and whatever of the product the tests find wrong.

- **Typing on AZERTY.** `sessionlib.Machine.type` types a character by
  the key that gives it on the machine's keyboard: a table for the
  French keyboard beside the Spanish one, the letters, the digits, which
  are shifted on AZERTY, the punctuation the tests type, the accented
  letters with keys of their own and the dead circumflex. The machine's
  keyboard is its language's, as `LANGUAGES` says.
- **`LANGUAGES["fr"]`**: `fr_FR.UTF-8`, keyboard `fr`, the words the
  tests look for, as the catalogues and the lessons have them and never
  written anew, Chromium's `fr` translation, ports and a machine number
  of its own. `tests/run session-fr`, and `KIDUX_VM_LANGUAGE=fr` for the
  quick loop.
- **The tests of every language, in French**: each session test that
  says `EVERY_LANGUAGE = True` gains its French words where it has words
  by language. A test that is Spanish only stays so.
- **The typing course** (`25-module-tuxtype.py`): in French the first
  lesson typed whole, on AZERTY, with no key logged without a finger;
  and the drill of lesson 15, the dead circumflex and then the vowel,
  with the practice's error count at 0, as the Spanish run types the
  acute accent. This is what settles what its author could not try. If
  it fails with the keys a PC's AZERTY keyboard sends, that is a finding
  for the designer before anything else is built: what Tux Typing logs,
  what the same two keys give in the panel's name field, and whether the
  Belgian and the Canadian keyboards do the same.
- A screen whose French does not fit, or a word left in English or
  Spanish on a French screen, is listed for the designer with its
  picture, not reworded here: the words are the translator's.

Tests: `tests/run vm up` with `KIDUX_VM_LANGUAGE=fr`, `vm push` of the
packages of L1, each every-language test alone, then the French run
whole once, on a machine of its own.

**What the French run finds, and what is done with it.** The typing
course passes on a PC's AZERTY keys, lesson 15 with no error. The rest:

- The adult's files type as on an American keyboard whatever the
  computer's: Thunar runs in a labwc of its own, started with a clean
  environment. The daemon gives `kidux-files` the computer's keyboard,
  as `XKB_DEFAULT_LAYOUT` and `XKB_DEFAULT_VARIANT` (kidux-daemon 0.3.42).
- The panel's children page fits 1280x800 whole in the three languages,
  the notice shown (D30): the time used and the limit on a line of their
  own, and under it *Give more time* with its buttons and *Left today*
  with its number and *Set*; the password and the same again on one
  row, under the one label, the second said by its placeholder; the
  language and the keyboard on one row, as on the System page (L5). The
  form's rows are 6 pixels apart, so that a notice and a field's mark
  fit with it.
- The launcher bar's question on a module that does not close: its
  sentence takes the room between *Home* and the buttons at the right, on
  two lines if it needs them, cut with an ellipsis only beyond that; its
  two buttons stay whole; *Lock*, the drives' button and the bell neither
  move nor shrink, which `16-module-open.py` checks with a stick in, in
  the three languages (kidux-launcher 0.3.27).
- A colon after a label is not added by code: the pattern `{label}:` is
  translated (`vocabulary.labelled`), French `{label} :` with the
  no-break space the French catalogue uses (U+00A0).
- A child's name with a comma, a colon or an equals sign, which `chfn`
  refuses in the account's full name, is refused by the daemon as an
  invalid name, and the panel says so under the field (section 6).
- The translator's finding of a child typing as on an American keyboard
  after his language changed to French is closed: his test changed the
  language before a restart, the old sign-in screen still running. On the
  test machine the change gives the child's session the French keyboard.
- Scratch, in French, shows a horizontal scrollbar: its own menu bar is
  wider than 1280 pixels. It is upstream's, and left.
- Four tests held only in Spanish and English, or no longer held: the
  French downloads folder, Wikipédia's title, French guillemets with
  their spaces, and test 14's kernel before the newest, which a machine
  upgraded since its image already has.

### L3 — The battery, the release and the pictures

`ci/test-release.sh`, `tests/lib/doc-screenshots.txt`, `tests/project/`,
`docs/fr/`, `README.fr.md`.

- A stage `test: session-fr`, beside the other two and at the same time;
  `--only session-fr`; the pictures `session-fr-NN-…`, `install-fr-NN-…`
  and `trial-fr-NN-…` kept and compared as the others are; and a release
  run copies the guide's pictures into `docs/images/fr/` from the French
  runs. The languages are named once, in one place the script and the
  tests read.
- The French documents show their own pictures: every `images/en/` in
  `docs/fr/` and `README.fr.md` becomes `images/fr/`. A picture only the
  Spanish run takes is taken in French too when a French document shows
  it, or the document shows none: found here, listed for the designer.
  The one exception is the five pictures of Debian's own installer,
  `install-debian-*.png`, which are taken by hand: the French guide keeps
  the English ones.
- `tests/project/docs.sh`: its two loops that say `en es`, the
  affiliation sentences and Kydux's row, take the languages `docs/` has,
  with the French sentences as the French pages have them.
- Three session machines, the acceptance machine and the installation
  run together within this machine's memory, as measured: with the three
  session machines up, of 2 GB each, the machine uses 11 GB of its
  31.5 GB and has 20.5 GB free, room for the acceptance machine's 2 GB
  and the installation's 4 GB. The French run goes beside the other two.

Tests: `tests/run project`; `tests/run session-fr` whole; the pictures
looked at, each French one beside its English one.

### L4 — The image, its installation and the trial image

`image/`, `tests/lib/install-vm.py`, `ci/build-trial-image.py`,
`ci/publish-image.sh`.

- The boot menu gains a French entry, and its safe-graphics one, with
  `kidux.lang=fr_FR.UTF-8 kidux.keyboard=fr` (section 6's words).
- What the installer says that is Kidux's own, its branding and the
  first start, is looked at in French: what is not translated is listed
  for the designer, for the translator.
- The installation test gains French by UEFI, as English has it.
- A French trial image, with the family `docs/fr/try.md` describes, its
  names and passwords as that page says them; the release's files gain
  `trial-fr.qcow2` and `trial-fr.ova`, and `kidux-trial-fr.*` leads to
  them.

Tests: `ci/build-image.sh`, `tests/run install`, `ci/build-trial-image.py
fr`, the pictures looked at.

### L5 — The computer's keyboard, any of them

`kidux-greeter`, `kidux-daemon`, `kidux-session`, `kidux-common`.

- **The keyboard is the computer's.** The one chosen at the first start
  or on the System page is every session's, and the trusted screens',
  unless a child was given one of his own. A child's language never
  changes a keyboard, at his making or afterwards.
- Where the computer's keyboard is chosen, the first start's page and the
  System page, the language's keyboards are offered as they are, and
  after them *Another keyboard…* (section 6's words). It opens the list
  of every layout xkeyboard-config has, named in the screen's language by
  xkeyboard-config's own catalogue, in that language's order, the
  language's own keyboards first; a layout that has variants then offers
  them, the plain one first. No name of a keyboard is written in Kidux's
  catalogue for it.
- The keyboard chosen has a page with a line to try it on before it is
  kept, typed on it by libxkbcommon (`kidux_greeter/keymap.py`), since
  the screen takes a keyboard only when it starts. At the first start
  *Continue* keeps it, and the adult password, typed next, is typed on
  it. On the System page the adult password, typed on it on the same
  page, keeps it: the sign-in screen never gets a keyboard the password
  cannot be typed on.
- **The child's page** shows his keyboard beside his language, on one
  row: *The computer's* (section 6's words), or the one he was given. The
  adult can give that child another, from the same list, or give him the
  computer's again. A new child has none of his own.
- **At the upgrade** every existing child counts as having no keyboard of
  his own, whatever his profile holds: until then nobody could choose
  one, and every stored value came from the language. Only a keyboard
  chosen on the child's page afterwards is his own.
- The trusted screens, the sign-in screen, the lock screen and the
  panel, are typed on the computer's keyboard (D29); a child's own
  keyboard is his session's.
- A keyboard is a layout, `us`, or a layout and its variant, `ch:fr`.
  The daemon takes one that xkeyboard-config lists and refuses another;
  the session and the trusted screens get `XKB_DEFAULT_LAYOUT` and
  `XKB_DEFAULT_VARIANT`. A keyboard chosen so is shown by its name on
  the System page and on the child's, as the others are.
- The image's boot menu and the installer are left as they are: the
  installer has its own keyboard page.

Tests: unit, daemon (a layout and a variant taken, an unknown one
refused, the child's and the computer's alike; a child with no keyboard
of his own; the upgrade forgetting every one stored), greeter (the list,
the variants, the choice kept, the language's own still first; a
child's language changing no keyboard; *The computer's* on the child's
page) and the session's (a child's own keyboard, or the computer's); on
the machine, in the test that owns the keyboard page, a Spanish first
start that chooses the United States' keyboard from the list and types
the adult password on it; a Spanish computer with a French child, who
types on the Spanish keyboard; a child given another keyboard, who types
on that one; a variant seen in the session's environment; the pictures
of the list and of the child's page looked at in the three languages.

### L6 — The website in French

`site/fr.toml`, with the keys of `site/en.toml`, which
`tests/project/site.py` holds them to. Its words are the translator's,
and came as pull request 5. Nothing is built for it in this plan: the
owner merges it after the release, when `docs/images/fr/` is on `main`,
since `ci/build-site.py` refuses a language without its pictures; until
then the site stays in two languages, which `ci/build-site.py` does by
itself.

### L7 — The documents, D132 and D133, and closing

- The English and Spanish documents lead to the French ones as they lead
  to each other: the README, the guide, `try.md` and each module's page.
- Scratch's and TurboWarp's file menus, named in `docs/en/` and
  `docs/es/` as the editors show them in each language, read from the
  session pictures: *Load from your computer* where Scratch leaves it in
  English, TurboWarp's own entries.
- The user guide, in the three languages in the same commit: the first
  start's and the System page's keyboards, with *Another keyboard…*, and
  a child's keyboard on his page, *The computer's* or his own.
- `docs/dev/architecture.md`: D132 and D133, and the
  internationalisation section with three languages; `greeter.md`,
  `panel.md` and `daemon.md` for the keyboards. `docs/dev/` pages that say two languages:
  `tests/README.md`, `image.md`, `website.md`, `packaging.md`,
  `modules.md` where they do. `CLAUDE.md`: the user documentation is
  `docs/en/`, `docs/es/` and `docs/fr/`, changed in the same commit, and
  the product ships the three.
- `docs/dev/roadmap.md`: the third language ticked.
  `docs/dev/README.md`: this plan *built*; this plan in the present.

Tests: `tests/run project`; the French run whole once more, with no
failure; the every-language tests in Spanish and English for the screens
laid out anew in L2 and L5, and their pictures, the child's page and the
bar's question, looked at in the three languages.

Then the last message, for the owner, in Spanish: what was built, step
by step with its commit; what the French run found, with its pictures;
what is listed for the translator; and the prompt for the designer, in
English.

## 3. Packages and versions

Every package of section 1's list at its next version. What L2 finds
changes `kidux-daemon` (0.3.42) and `kidux-launcher` (0.3.27) besides;
L5 changes `kidux-session` too, at its next version. No other package
changes unless a step finds a fault in one, which then gets its next
version too.

## 4. What was decided

By the owner: Kidux takes French from its volunteer (2026-12-09), with
*tu* for the adult as for the child (2026-12-11); the pull request is
merged as it is and released, and a keyboard can be chosen apart from the
language; the keyboard is the computer's, and a child has one of his own
only when the adult gives it (2026-12-14). The translator reviews the
French when Kidux changes (his word, 2026-12-10).

Taken by the plan, for the owner to overturn:

- **D132 — French is Kidux's third language.** Translated by a
  volunteer and kept by him: a text that changes is written in French
  in the same commit, by whoever changes it, and he reviews it. A
  language Kidux ships has its catalogues complete, its documents with
  their own pictures, a run of the session tests on its own keyboard, an
  entry in the image's boot menu and a trial image; the website follows
  when its words are there. The one picture a French document shows in
  English is Debian's installer, whose five pictures are taken by hand.
  The adult is *tu*, as the child is.
- **D133 — The keyboard is the computer's, and any keyboard
  xkeyboard-config has can be chosen, whatever the language.** The one
  chosen at the first start or on the System page is every session's,
  unless the adult gives a child one of his own on his page; a child's
  language never changes a keyboard. The language's own few are offered
  first, as they were, and *Another keyboard…* leads to all of them,
  variants included, named by xkeyboard-config's own translations; a
  child's keyboard is chosen from the same list. At the upgrade no
  existing child has a keyboard of his own. The trusted screens are typed
  on the computer's keyboard (D29).
- French is released when its session run passes, the website or not.
- The words the plan needs and the translator has not written, the boot
  menu's two entries, are section 6's, for him to correct.

## 5. What can go wrong

| What | What the plan does |
|---|---|
| The circumflex lesson fails on a PC's AZERTY keys too | L2 finds it first and stops for the designer: the course is not released with a lesson that cannot be passed |
| The tests' AZERTY table types a wrong key, and a test fails for it | The table is tried alone first, typing every character it holds into the panel's name field |
| A French label does not fit at 1280 by 800 | The every-language tests say so; the screen is laid out to fit every language, as the children page and the bar's question are (L2), and a word that still does not fit goes to the translator with its picture |
| A child keeps a keyboard that came from his language, not from the adult | The upgrade forgets every keyboard stored before it (L5) |
| Three session machines at once do not fit in this machine's memory | Measured in L3: they fit, with the acceptance machine and the installation beside them |
| An older machine takes minutes to make the French locale at the upgrade | It does once, inside the update, which the computer waits for before turning off (D130) |
| A keyboard chosen from the list cannot type the adult password, and the family is locked out of the panel | The line to try it on comes before the password; the first start can go back to the keyboard page; the panel changes the keyboard only after the password was typed |
| A list of a hundred keyboards is hard to use with keys alone | The language's own stay first and need no list; in the list a typed letter goes to the names that begin with it |
| The French documents name a picture no run takes | `tests/project/docs.sh` fails; L3 lists it |
| The site goes out in French with words nobody French has read | Its words are the translator's own, merged after the release (L6) |
| The translator's commits get other dates or hashes at the push | They are on GitHub already, by the merge; `ci/push.sh` dates only what GitHub has not |
| Something is pushed, released or published before the owner's yes | Never: nothing is released as part of this plan |

## 6. The words

*Another keyboard…* · *Otro teclado…* · *Autre clavier…*; the line to
try it on, *Type here to try the keyboard* · *Escribe aquí para probar el
teclado* · *Tape ici pour essayer le clavier*; on the child's page, his
keyboard when he has none of his own, *The computer's* · *El del
ordenador* · *Celui de l'ordinateur*; under a name the computer cannot
keep, *A name cannot have a comma, a colon or an equals sign.* · *Un
nombre no puede llevar coma, dos puntos ni signo igual.* · *Un prénom ne
peut pas contenir de virgule, de deux-points ni de signe égal.*; and a
label's colon, `{label}:` · `{label}:` · `{label} :`, the French with a
no-break space. The French, as the boot menu's below, is for the
translator to correct.

The boot menu:

- *Installer Kidux*
- *Installer Kidux (mode graphique sans échec)*
- the submenu's title gains *Mode graphique sans échec* after the other
  two.

## 7. What the owner tries by hand

On a machine with Kidux, after the designer's review: French chosen on
the panel's System page and Spanish chosen again; a child made in
French, who signs in and types on the computer's keyboard; a Spanish
child beside it, unchanged; *Another keyboard…* on the System page, an
English keyboard for the computer, which every child then types on; and
a child given a keyboard of his own on his page.

## 8. After it

The designer reviews the build and releases, at the owner's word of
2026-12-14.
