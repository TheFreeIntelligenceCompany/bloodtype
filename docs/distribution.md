# Distribution and attribution

Typo in Blood is a port of [typo](https://github.com/TheFreeIntelligenceCompany/typo)
0.1.51, which began as an independent port of Pi 1.0.0 by Mario Zechner and the Pi
contributors (tag `v1.0.0`, commit `a13d35a742c6ef8462812a28fbe1d8c8b7431c32`).

## Downloads

Each [release](https://github.com/TheFreeIntelligenceCompany/typo-blood/releases) holds:

| File | For |
| --- | --- |
| `typo-<version>-aarch64-apple-darwin.tar.gz` | Mac with Apple silicon, macOS 15 or newer |
| `typo-<version>-x86_64-unknown-linux-gnu.tar.gz` | Linux on x86-64 with AVX2, glibc 2.35 or newer |
| `SHA256SUMS.txt` | The checksum of each archive |
| `manifest.json` | What `typo update --self` reads to find a newer version |

To check a download, put `SHA256SUMS.txt` beside it and run:

```sh
shasum -a 256 --ignore-missing -c SHA256SUMS.txt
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
python3 tools/package.py typo-rust.tar.gz dist aarch64-apple-darwin=./typo
```
