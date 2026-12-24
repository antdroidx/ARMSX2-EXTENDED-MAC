# ARMSX2 Extended for Apple Silicon

A native macOS ARM64 preview of ARMSX2 Extended, updated with the Android 0.2.7 engine fixes.

This repository keeps the legacy texture replacement behavior that current upstream ARMSX2 does not match. Its source overlay preserves both legacy JD4029 and current hashing, with `Auto` selecting legacy hashing for NCAA Football 06 (`SLUS-21214`).

## Download

Download `ARMSX2-Extended-macOS-arm64-*.tar.xz` from [GitHub Releases](../../releases), extract it, and open `ARMSX2 Extended.app`.

Use `0.2.7-preview.1` or later for the engine updates described here. The existing `0.1.0-preview` archive uses the older RC4 engine. See the [0.2.7 build record](BUILD_RESULTS.md) and [publishing workflow](../../actions/workflows/build-macos.yml) for validation and package availability.

The preview is ad-hoc signed. If macOS blocks the first launch, right-click the app and choose **Open**, or remove the quarantine attribute:

```sh
xattr -dr com.apple.quarantine "ARMSX2 Extended.app"
```

## What is included

- Native Apple Silicon ARM64 EE, IOP, VU0, and VU1 recompilers.
- Legacy texture hash compatibility and Android 0.2.7's opacity correction, including native Metal support. Replacement pixels and stored alpha are preserved; the older atlas pixel conversion is disabled.
- Coherent alpha metadata when asynchronous replacements update cached textures.
- Repeated palette/pipeline lookup caches and once-per-frame Vulkan allocator updates. Palette caching also benefits Metal; Vulkan-specific changes apply only to Vulkan builds.
- Auto/Legacy/Current texture replacement selection in the desktop graphics settings, globally or per game.
- Persistent texture filename indexing and bounded async texture streaming.
- 128 MB exposed EE RAM and selectable fast memory.
- Folder memory cards with the existing stored geometry preserved, matching Android 0.2.7.
- NCAA defaults: mipmapping off, PS2 bilinear and trilinear filtering.
- Metal rendering and the desktop PCSX2 Qt interface.

No game, BIOS, or copyrighted texture files are included. Use a BIOS dumped from a PS2 console you own and legally sourced game images.

## Testing status

The build workflow compiles and checks the app on GitHub-hosted Apple Silicon macOS runners. Those checks cover source patch integrity, texture hashing, Metal/Vulkan/OpenGL opacity factors, asynchronous alpha metadata, palette/pipeline cache lifetimes, texture cache/streaming behavior, Vulkan sampler and transfer behavior, VIF pairing, and fastmem mapping. Native Metal shaders are compiled as part of the app build. See [0.2.7 Mac release notes](RELEASE_NOTES_0.2.7.md) for scope and test limits.

Gameplay testing on physical M1-M5 Macs is still community work. When reporting results, include:

- Mac model, chip, RAM, and macOS version.
- Renderer and graphics API.
- Game revision and whether the legacy NEXT texture pack is installed.
- Whether the issue occurs without replacement textures.
- A log from the launch and, for graphical issues, a screenshot.

Please report reproducible issues in [Issues](../../issues).

## Reproducible build

The build pins `SgtBilko76/ARMSX2-3D` commit `f4904cb5e3b322178e3815683e221f3ab9354d2e`, then applies the scripts in `scripts/` in a fixed order. Android 0.2.7 fixes come from overlay commit `5dca560600b9a52d02e95ef746d92fc1f01eb929`; macOS platform fixes remain in place. Both revisions are recorded in `SOURCE_LOCK.json`.

To inspect or replay the overlay locally:

```sh
git clone --recursive https://github.com/SgtBilko76/ARMSX2-3D.git source
git -C source checkout f4904cb5e3b322178e3815683e221f3ab9354d2e
python3 scripts/prepare_macos_source.py source
```

The repository is GPL-3.0 licensed. The underlying PCSX2 and ARMSX2 code remains subject to its upstream licenses.
