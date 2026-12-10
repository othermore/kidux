# Scratch and TurboWarp update plan

Two modules package an editor built from someone else's repository at a
commit this repository names (D68): Scratch, the official editor, and
TurboWarp. This plan takes each to its repository's newer state, with the
Node.js release their builds use, and nothing else: no change to how a
module is built, served or opened. It is built.

It follows phase-4c-plan.md's rules (section 3 there) and D93: a commit
per step, partial tests while building and never the battery, each package
at its next version at its first change and `~dev` builds of it until the
release.

## 1. What is packaged, and what the repositories have

The repositories read on 2026-12-09.

| | This plan's | What the archive holds until the release | The repository |
|---|---|---|---|
| Scratch, `scratchfoundation/scratch-editor` | `v15.4.0` (2026-12-01), commit `983e0c741f5500bd1d65996ea22dc723f635ca93`, as `15.4.0` | 15.2.0, commit `5fe8235`, as `15.2.0+build2` | `v16.0.0` and `v16.0.1` (2026-12-09) after it |
| TurboWarp, `TurboWarp/scratch-gui`, branch `develop` | `4dfc88243d751c8cb9cd824f386b224ec8b944ee` of 2026-12-07, as `0+git20261207` | commit `25c11c6` of 2026-09-15, as `0+git20260915`, 52 commits before | the same head |
| Node.js for both builds | 24.24.0 (2026-12-07), a security release | 24.21.0 | scratch-editor's `.nvmrc` names 24.22.3 at `v15.4.0` and 24.24.0 at `v16.0.1`, TurboWarp's names `v24` |

- **Scratch is at 15.4.0, not at 16.** The release notes of 15.3.0 and
  15.4.0 are updates of what the editor depends on (scratch-blocks,
  scratch-sb1-converter, scratch-l10n). 16.0.0 takes scratch-blocks into
  the repository as a package of its own and writes the licence files
  another way; it came out the day this plan was written, and its first
  correction the same day. It is left for a later update, once it has
  settled.
- **TurboWarp's 52 commits** update scratch-vm, scratch-render,
  scratch-blocks, scratch-paint and the addons, bring translations, and
  correct the backpack, monitors' dragging and the sound library under
  the debugger. Two of them are about Chromium 157's file dialogs on
  Windows, and change nothing on Linux.
- **What `ci/upstream/scratch.sh` holds on to is there at `v15.4.0`**:
  `packages/scratch-gui/scripts/prepare.mjs` downloads the micro:bit
  program with the two lines the script replaces,
  `packages/scratch-gui/webpack.config.js` has `publicPath: ''` once, and
  `scratch-webpack-configuration` 3.1.3's `src/index.cjs` says
  `publicPath = '/'` once.
- **What `ci/upstream/turbowarp.sh` holds on to is there at `4dfc882`**:
  `scripts/prepublish.mjs` downloads `scratch-microbit-1.2.0.hex.zip` with
  `crossFetch(url)` and checks its SHA-256.
- **The other programs built this way have not moved**: wwwBASIC,
  Blockly Games and ScratchJr's desktop port are at the commits packaged.
  Their `upstream.toml` keeps Node.js 24.21.0, which is what their
  tarballs were built with: a `node` changed without a build would say
  something that is not so.

### What the builds found

Built on the development machine, hija, on 2026-12-09.

- **Both build with Node.js 24.24.0 and their scripts as they are.**
  Scratch's build takes seven minutes and TurboWarp's three and a half;
  `--from-source`, offline, gives each tarball again byte for byte, in
  five minutes and one.
- **The tarballs and the packages:**

  | | Tarball | Its source | Package | Installed |
  |---|---|---|---|---|
  | Scratch `15.4.0` | 71,668,876 bytes, sha256 `53976345…` | 359,169,968 bytes | 93,986,180 bytes | 186,296 KiB |
  | Scratch `15.2.0+build2` | 71,673,732 bytes | | 89,552,932 bytes | 168,802 KiB |
  | TurboWarp `0+git20261207` | 5,145,224 bytes, sha256 `130d5856…` | 343,937,908 bytes | 5,176,628 bytes | 23,918 KiB |
  | TurboWarp `0+git20260915` | 5,164,124 bytes | | 5,195,332 bytes | 23,941 KiB |

  The packages are the `~dev` builds of this work and the archive's
  `15.2.0+build2.5` and `0+git20260915.5`.
- **Scratch 15.4.0 builds one page more**, `site-maintenance.html`, with
  a bundle of its own of 17.5 MB, most of what the installed package
  gains. The editor never opens it, as it never opens the player, the
  blocks-only page and the compatibility test that scratch-gui has built
  all along; all of them are packaged as built.
- **TurboWarp's site refers to nothing at the server's root** but
  `/images/mystuff.png`, which `ci/upstream/turbowarp.sh` already allows
  and says why.
- **The hosts the editors ask for are the ones their manifests name**,
  `assets.scratch.mit.edu` and `cdn.assets.scratch.mit.edu`, before the
  update and after it, from Chromium's net log with a character, a
  backdrop and a sound taken from each library. Nothing of the editors'
  is refused; what the wall refuses is Chromium's own, Google's update,
  autofill, safe browsing and accounts, the same in both versions.
- **A project saved with Scratch 15.2.0** (two sprites, one with a block
  and a sound from the library, a backdrop from it) **opens whole** in
  Scratch 15.4.0 and in TurboWarp's new build; saved again from 15.4.0,
  it says so in its `meta`.
- **The pictures `module-scratch` and `module-turbowarp`** show each
  editor as the guide's do, but for one thing in TurboWarp's: the faint
  picture of the selected sprite in the code area's top right corner is
  not there. TurboWarp's new build leaves it out for the project it
  starts with, opened by keyboard or by a click, and after a hundred
  seconds, a click on the code area or on the sprite, or the small
  stage; with a project opened from a file, it draws it. Nothing else
  of the editor is missing.

## 2. Steps

| Step | What | Size |
|---|---|---|
| U1 | Scratch 15.4.0, built with Node.js 24.24.0 | S |
| U2 | TurboWarp at its commit of 2026-12-07, built with Node.js 24.24.0 | S |
| U3 | The documents, and closing | S |

### U1 — Scratch 15.4.0

`kidux-module-scratch`.

- `upstream.toml`: `commit` `983e0c741f5500bd1d65996ea22dc723f635ca93`,
  `version` `15.4.0`, `node` `24.24.0`, `sha256` and `source_sha256`
  written by the first build.
- `ci/build-upstream.sh kidux-module-scratch`, then `--from-source`,
  which gives the same tarball byte for byte. Nothing is published to
  GitHub in this step: the tarballs stay in `build/upstream/`.
- The build takes Node.js 24.24.0 and `ci/upstream/scratch.sh` as it is:
  each of the script's own checks finds what it replaces (section 1).
- `debian/changelog` and `module.toml`: version `15.4.0`, dated by
  `ci/hours.py changelog-date kidux-module-scratch` after reading the
  changelog on `origin/main`, in a sentence a family could read.
- What the editor asks of the network: the manifest's `hosts` are
  `assets.scratch.mit.edu` and `cdn.assets.scratch.mit.edu`. With the
  module open on the machine, a character and a backdrop are taken from
  the library and a sound played, and the editor asks for no other host
  (section 1).

Tests: `tests/run unit kidux-module-scratch`, `tests/run project`
(`upstream.sh`: the changelog starts with the tarball's version, both
sums whole), `tests/run vm push kidux-module-scratch` and `tests/run vm
test 26` on the Spanish machine, the picture `module-scratch` looked at.

### U2 — TurboWarp at 2026-12-07

`kidux-module-turbowarp`. As U1: `commit`
`4dfc88243d751c8cb9cd824f386b224ec8b944ee`, `version` `0+git20261207`,
`node` `24.24.0`, the build and `--from-source`, the changelog and
`module.toml` at `0+git20261207`, its `hosts` looked at the same way, its
unit tests, `vm push` and `tests/run vm test 27`, the picture
`module-turbowarp` looked at.

`ci/upstream/check-site.py` is given `/images/mystuff.png` as the one
reference from the root the site may keep, as `ci/upstream/turbowarp.sh`
gives it and says why; it finds no other.

### U3 — The documents, and closing

- `docs/dev/architecture.md`, the modules' table: Scratch 15.4.0,
  TurboWarp `0+git20261207`.
- `docs/dev/README.md`: this plan *built*; and this plan in the present,
  with what the builds found.
- The user guide and the modules' pages name no version, and their words
  hold for both pictures: they are not changed.

Then the last message, for the owner, in Spanish: what was built, step by
step with its commit; what each build found; the size of each package
before and after; and the prompt for the designer, in English.

## 3. Packages and versions

`kidux-module-scratch` 15.4.0 and `kidux-module-turbowarp` 0+git20261207,
each the tarball's version, as a first packaging of a tarball is. Both
sort above what the archive holds (`15.2.0+build2.5`, `0+git20260915.5`).
No other package changes.

## 4. What was decided

By the owner, 2026-12-09: Scratch and TurboWarp are updated, and released
when that is done.

Taken by the plan, for the owner to overturn:

- Scratch stops at 15.4.0; 16 waits until it has settled.
- Node.js 24.24.0 for the two builds; the three programs not built again
  keep the release they were built with.
- The tarballs are published to this repository's releases
  (`ci/build-upstream.sh <package> --publish`) by the designer at the
  release, inside the GitHub hours (D114), before the push: nothing
  reaches GitHub while this plan is built.

## 5. What can go wrong

| What | What the plan does |
|---|---|
| A build script's check fails: the repository changed what the script replaces | The script says which; it is mended to the new shape and the plan says what changed |
| The site refers to something at the server's root, and the editor never gets past loading | `check-site.py` fails the build; the session test waits for the editor's own colours |
| Node.js 24.24.0 breaks a build | Scratch falls back to 24.22.3, which its repository names; TurboWarp's names any 24 |
| `--from-source` gives other bytes | The version's source is not whole: what the build fetched outside `fetch.sh` is found and fetched through it |
| The editor asks a host the manifest does not allow | Seen with the module open; told to the designer, who decides whether the manifest gains it |
| The session test's keys no longer reach what they reached, the editor's page having changed | The test is mended to the page as it is, and the picture looked at |
| A project a child saved with the version before does not open | Both editors read `.sb3` as before within a major version; one saved with 15.2.0 is opened in 15.4.0 on the machine, by hand, in U1 |
| Something is pushed, released or published before the release | Never: nothing goes to GitHub in U1 to U3 |

## 6. After it

The designer reviews the build, publishes the two tarballs and releases,
at the owner's word of 2026-12-09.
