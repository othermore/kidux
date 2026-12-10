# Scratch and TurboWarp update plan

Two modules package an editor built from someone else's repository at a
commit this repository names (D68): Scratch, the official editor, and
TurboWarp. Both repositories have gone on since. This plan takes each to
its newer state, with the Node.js release their builds use, and nothing
else: no change to how a module is built, served or opened.

It follows phase-4c-plan.md's rules (section 3 there) and D93: a commit
per step, partial tests while building and never the battery, each package
at its next version at its first change and `~dev` builds of it until the
release.

## 1. What is there, and what the repositories have now

Read on 2026-12-09.

| | Packaged | The repository now |
|---|---|---|
| Scratch, `scratchfoundation/scratch-editor` | 15.2.0, commit `5fe8235`, as `15.2.0+build2` | `v15.3.0` (2026-10-23), `v15.4.0` (2026-12-01, commit `983e0c741f5500bd1d65996ea22dc723f635ca93`), `v16.0.0` and `v16.0.1` (2026-12-09) |
| TurboWarp, `TurboWarp/scratch-gui`, branch `develop` | commit `25c11c6` of 2026-09-15, as `0+git20260915` | 52 commits on: `4dfc88243d751c8cb9cd824f386b224ec8b944ee` of 2026-12-07 |
| Node.js for both builds | 24.21.0 | 24.24.0 (2026-12-07), a security release; scratch-editor's `.nvmrc` names 24.22.3 at `v15.4.0` and 24.24.0 at `v16.0.1`, TurboWarp's names `v24` |

- **Scratch goes to 15.4.0, not to 16.** The release notes of 15.3.0 and
  15.4.0 are updates of what the editor depends on (scratch-blocks,
  scratch-sb1-converter, scratch-l10n). 16.0.0 takes scratch-blocks into
  the repository as a package of its own and writes the licence files
  another way; it came out the day this plan was written, and its first
  correction the same day. It is left for a later update, once it has
  settled.
- **What `ci/upstream/scratch.sh` holds on to is still there at
  `v15.4.0`**: `packages/scratch-gui/scripts/prepare.mjs` downloads the
  micro:bit program with the two lines the script replaces, and
  `packages/scratch-gui/webpack.config.js` has `publicPath: ''` once.
  `scratch-webpack-configuration` is 3.1.3 there; whether its
  `src/index.cjs` still says `publicPath = '/'` once is seen at the build,
  which stops with the script's own sentence if it does not.
- **What `ci/upstream/turbowarp.sh` holds on to is still there at
  `4dfc882`**: `scripts/prepublish.mjs` downloads
  `scratch-microbit-1.2.0.hex.zip` with `crossFetch(url)` and checks its
  SHA-256.
- **The other programs built this way have not moved**: wwwBASIC,
  Blockly Games and ScratchJr's desktop port are at the commits packaged.
  Their `upstream.toml` keeps Node.js 24.21.0, which is what their
  tarballs were built with: a `node` changed without a build would say
  something that is not so.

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
  empty, which the first build fills in.
- `ci/build-upstream.sh kidux-module-scratch`, then `--from-source`,
  which must give the same tarball byte for byte. Nothing is published
  to GitHub in this step: the tarballs stay in `build/upstream/`.
- A build that stops on one of the script's own checks says what the
  repository changed: the script is mended to the new shape, in the same
  commit, and the plan's section 1 says what it was. If Node.js 24.24.0
  is what the build cannot take, it is built with 24.22.3, the release
  the repository names at that tag, and section 1 says so.
- `debian/changelog` and `module.toml`: version `15.4.0`, dated by
  `ci/hours.py changelog-date kidux-module-scratch` after reading the
  changelog on `origin/main`, in a sentence a family could read.
- What the editor asks of the network: the manifest's `hosts` are
  `assets.scratch.mit.edu` and `cdn.assets.scratch.mit.edu`. With the
  module open on the machine, a character and a backdrop are taken from
  the library and a sound played; a host the editor now asks for and the
  manifest does not name is a finding for the designer, not a line added
  by the way.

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
reference from the root the site may keep; another it finds is looked at
before it is allowed, and the script says why, as it does for that one.

### U3 — The documents, and closing

- `docs/dev/architecture.md`, the modules' table: Scratch 15.4.0,
  TurboWarp `0+git20261207`.
- `docs/dev/README.md`: this plan *built*; and this plan in the present,
  with what the builds found.
- The user guide and the modules' pages name no version: they change only
  if a picture shows something a page describes otherwise.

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
