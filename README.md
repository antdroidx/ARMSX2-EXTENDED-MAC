# ARMSX2 Extended for Apple Silicon

A native macOS ARM64 preview of the ARMSX2 Extended engine used by NCAA NEXT.

This repository keeps the legacy texture replacement behavior that current upstream ARMSX2 does not match. Its source overlay preserves both legacy JD4029 and current hashing, with `Auto` selecting legacy hashing for NCAA Football 06 (`SLUS-21214`).

## Download

Download `ARMSX2-Extended-macOS-arm64-*.tar.xz` from [GitHub Releases](../../releases), extract it, and open `ARMSX2 Extended.app`.

The preview is ad-hoc signed. If macOS blocks the first launch, right-click the app and choose **Open**, or remove the quarantine attribute:

```sh
xattr -dr com.apple.quarantine "ARMSX2 Extended.app"
```

## What is included

- Native Apple Silicon ARM64 EE, IOP, VU0, and VU1 recompilers.
- Legacy texture hash compatibility and the verified NCAA atlas alpha correction.
- Persistent texture filename indexing and bounded async texture streaming.
- 128 MB exposed EE RAM and selectable fast memory.
- 64 MB folder memory cards.
- NCAA defaults: mipmapping off, PS2 bilinear and trilinear filtering.
- Metal rendering and the desktop PCSX2 Qt interface.

No game, BIOS, or copyrighted texture files are included. Use a BIOS dumped from a PS2 console you own and legally sourced game images.

## Testing status

The build is compiled and checked on GitHub-hosted Apple Silicon macOS runners. Those checks cover source patch integrity, texture hashing, alpha normalization, texture cache/streaming behavior, Vulkan sampler and transfer behavior, VIF pairing, and fastmem mapping.

Gameplay testing on physical M1-M5 Macs is still community work. When reporting results, include:

- Mac model, chip, RAM, and macOS version.
- Renderer and graphics API.
- Game revision and whether the legacy NEXT texture pack is installed.
- Whether the issue occurs without replacement textures.
- A log from the launch and, for graphical issues, a screenshot.

Please report reproducible issues in [Issues](../../issues).

## Reproducible build

The build pins `SgtBilko76/ARMSX2-3D` commit `f4904cb5e3b322178e3815683e221f3ab9354d2e`, then applies the scripts in `scripts/` in a fixed order. The source lock is recorded in `SOURCE_LOCK.json`.

To inspect or replay the overlay locally:

```sh
git clone https://github.com/SgtBilko76/ARMSX2-3D.git source
git -C source checkout f4904cb5e3b322178e3815683e221f3ab9354d2e
python3 scripts/prepare_macos_source.py source
```

The repository is GPL-3.0 licensed. The underlying PCSX2 and ARMSX2 code remains subject to its upstream licenses.
