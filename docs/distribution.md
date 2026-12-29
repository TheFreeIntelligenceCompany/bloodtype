# Distribution and attribution

Blood port of bloodtype, an independent port of Pi 1.0.0 (upstream credit: Mario Zechner and the
Pi contributors; reference tag `v1.0.0`, pinned commit
`a13d35a742c6ef8462812a28fbe1d8c8b7431c32`). This file covers installable
artifacts, staged docs/examples and notices, and clean-install verification.

The `/changelog` command reads `CHANGELOG.md` from the same package directory
as the bundled docs. A standalone binary without release notes displays
“No changelog entries found.” The archive ships BloodType's own
release notes as `CHANGELOG.bloodtype.md`.

Each [release](https://github.com/TheFreeIntelligenceCompany/typo-blood/releases) holds:

| File | For |
| --- | --- |
| `typo-<version>-aarch64-apple-darwin.tar.gz` | Mac with Apple silicon, macOS 15 or newer |
| `typo-<version>-x86_64-unknown-linux-gnu.tar.gz` | Linux on x86-64 with AVX2, glibc 2.35 or newer |
| `SHA256SUMS.txt` | The checksum of each archive |
| `manifest.json` | What `typo update --self` reads to find a newer version |

| Target | Runner (native) | Archive | Notes |
| --- | --- | --- | --- |
| `aarch64-apple-darwin` | `macos-15` (ARM64) | `bloodtype-<version>-aarch64-apple-darwin.tar.gz` | Native macOS Apple Silicon |
| `x86_64-unknown-linux-gnu` | `ubuntu-22.04` (X64) | `bloodtype-<version>-x86_64-unknown-linux-gnu.tar.gz` | Portable glibc ≥ 2.35 (Ubuntu 22.04+/Debian bookworm+) |
| `aarch64-unknown-linux-gnu` | `ubuntu-24.04-arm` (ARM64) | `bloodtype-<version>-aarch64-unknown-linux-gnu.tar.gz` | glibc ≥ 2.39 (Ubuntu 24.04+/Debian trixie+) |
| `x86_64-unknown-linux-musl` | `ubuntu-24.04` (X64) | `bloodtype-<version>-x86_64-unknown-linux-musl.tar.gz` | Static Linux X64: Alpine, Homebrew, and glibc older than the gnu build needs |
| `aarch64-unknown-linux-musl` | `ubuntu-24.04-arm` (ARM64) | `bloodtype-<version>-aarch64-unknown-linux-musl.tar.gz` | Static Linux ARM64: Alpine, Homebrew, and glibc older than the gnu build needs |
| `x86_64-pc-windows-msvc` | `windows-2025` (X64) | `bloodtype-<version>-x86_64-pc-windows-msvc.zip` | Native Windows X64 |

Every archive is built on its native runner architecture — no emulation is claimed as native evidence. `.github/workflows/distribution.yml` runs on `freepi-v*` tag pushes and manual `workflow_dispatch`:

1. Builds, tests, packages, and clean-install-verifies each target archive with `.sha256` and `.manifest.json`.
2. Runs `scripts/assemble_release_manifest.py` to generate the aggregate `manifest.json` (`kind: "bloodtype-managed-release"`, consumed by `install.sh`, `install.ps1`, and `bloodtype update --self`) plus `SHA256SUMS.txt`.
3. Runs `scripts/render_homebrew_formula.py` to generate `free-bloodtype-code.rb` from the verified digests (template in `packaging/homebrew/bloodtype-code.rb`).
4. Publishes the `freepi-v<version>` GitHub Release (including `install.sh`, `install.ps1`, `manifest.json`, `SHA256SUMS.txt`, `free-bloodtype-code.rb`, and all target archives), and pushes `Formula/free-bloodtype-code.rb` to `TheFreeIntelligenceCompany/homebrew-tap` automatically when `HOMEBREW_TAP_TOKEN` is configured.
5. Publishes `free-bloodtype-code` to npm automatically via OIDC Trusted Publishing (`publish-npm` job, `id-token: write`, `npm publish --provenance --access public`) once `TheFreeIntelligenceCompany/typo` (`distribution.yml`) is linked under Trusted Publisher on npmjs.com. Existing GitHub Releases can also be published to npm via `workflow_dispatch` with `npm_only_tag=freepi-vX.Y.Z`.
6. `[package.metadata.binstall]` in `Cargo.toml` describes the release archives for `cargo binstall`. `cargo binstall free-bloodtype-code` works only after the crate is published to crates.io.

**Windows coverage:** the `acp_and_mcp_server`, `context_budget` and `features_v2` integration suites use script-based fake `curl` fixtures and run on Unix only.

**Naming:** the Cargo package, npm package, and Homebrew formula are `free-bloodtype-code`, because `bloodtype` belongs to unrelated projects on crates.io and npm. The command, Rust library crate, and release archive names stay `bloodtype`.

The installers and managed updater accept both legacy `v<version>` and current `freepi-v<version>` release tags. When the latest-release response includes `tag_name`, the updater uses that exact tag. A bare semantic-version pin tries legacy `v<version>` first, then `freepi-v<version>` if no manifest is found; a pin containing either tag prefix uses that tag exactly. Custom installer API bases continue to receive the semantic version as their path segment. `cargo binstall free-bloodtype-code` uses the current `freepi-v<version>` release family.

Managed binaries shipped before tag-aware updates, including `v0.1.4`, cannot repair this transition themselves. Rerun the current installer to replace them; the old executable is not retroactively fixed.

Staged layout (the layout `src/package_docs.rs` discovers, `bin/` form):

```
bloodtype-<version>-<target>/
  bin/bloodtype[.exe]         README.md (Pi 1.0.0)   docs/ (Pi 1.0.0, whole)
  examples/ (Pi 1.0.0, whole)                   LICENSE (this project)
  LICENSE.pi (Pi 1.0.0 MIT)                     NOTICE
  LICENSE.get-east-asian-width                  LICENSE.partial-json
  LICENSE.typebox
  README.bloodtype.md (this project)                 CHANGELOG.bloodtype.md
  CHANGELOG.md (Pi 1.0.0 release notes)
```

## What an archive contains

- `bin/typo`, the program. It also works on its own, copied out of the archive.
- `README.typo.md`, this project's README, and `CHANGELOG.typo.md`, its release notes.
- `README.md`, `docs/`, `examples/` and `CHANGELOG.md` from Pi 1.0.0. Typo's system
  prompt names these files, so the agent can read them.
- `LICENSE`, `LICENSE.pi`, `NOTICE`, `THIRD_PARTY_NOTICES.md` and `licenses/`.

`/changelog` reads `CHANGELOG.md` in the same folder. Without it, Typo says that there
are no entries. Set `PI_PACKAGE_DIR` to use the files of another installation.

## Building an archive

`tools/package.py` takes the documents from a release archive of the Rust version with the
same version number, puts the Blood program in it, and writes the archives, the checksums
and `manifest.json` to a folder:

```sh
blood build --release
python3 scripts/package_distribution.py --binary ./bloodtype \
  --target aarch64-apple-darwin \
  --pinned-coding-agent /tmp/pi-v100-tag-current/packages/coding-agent \
  --pinned-root /tmp/pi-v100-tag-current --out-dir dist \
  --source-revision "$(git rev-parse HEAD)"
python3 scripts/verify_installed.py dist/bloodtype-*-aarch64-apple-darwin.tar.gz \
  --reference /tmp/pi-v100-darwin-reference/pi/pi
python3 benchmarks/verify_release.py /tmp/pi-v100-darwin-reference/pi/pi \
  ./bloodtype --candidate-revision "$(git rev-parse HEAD)" --strict
python3 -m unittest scripts.test_package_distribution benchmarks.test_verify_release
python3 scripts/test_distribution_pipeline.py
```

`scripts/test_distribution_pipeline.py` installs the built binary with
`install.sh` and updates it with `bloodtype update --self`. It needs
`./bloodtype` or `target/debug/bloodtype`; `distribution.yml` runs it after
the native release build on macOS and Linux.

`scripts/verify_installed.py` extracts to a fresh directory and, from the
installed artifact alone, checks: archive hash against `.sha256` and every
file hash against the manifest; `LICENSE`/`LICENSE.pi`/`NOTICE` ownership;
every prompt-advertised path exists on disk; `--version` and `--help`;
`bin/` path discovery; the system-prompt docs section and token estimate
(Pi heuristic, ceil UTF-16 units / 4); login help; standalone executable-relative
paths; and, with `--reference`, byte equality of the docs section and
normalized full prompt plus token equality against Pi 1.0.0 pointed at the
same staged package.

## Intentional observable differences

1. **Version string.** Installed `bloodtype --version` prints the crate version;
   Pi 1.0.0 prints `1.0.0`.
2. **Help text.** `bloodtype --help` is this project's own text (`src/help.txt`);
   Pi's help is headed "pi - AI coding assistant…". Command/flag surface is
   compatibility-tested elsewhere.
3. **Product name in prompt.** The system prompt says "operating inside
   BloodType," where Pi says "pi,". Prompt comparisons normalize only this and the
   install path.
4. **Standalone binary.** Copied without the archive's files, `bloodtype` uses its
   built-in guide instead of naming doc paths. Set `PI_PACKAGE_DIR` to use
   another installation.
5. **Upstream README placement.** The archive's `README.md` is Pi 1.0.0's
   (the prompt-advertised path); this project's README ships as
   `README.bloodtype.md`. Ownership is stated in `NOTICE`.
