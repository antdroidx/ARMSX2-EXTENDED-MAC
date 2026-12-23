#!/usr/bin/env python3
"""Apply the ARMSX2 Extended compatibility overlay to a pinned source tree."""
from pathlib import Path
import argparse
import subprocess
import sys

OVERLAY = Path(__file__).resolve().parents[1]

PATCHES = (
    "patch_next128.py",
    "patch_folder_memcard_64mb.py",
    "patch_texture_mode_settings.py",
    "patch_configstore_settings_verify.py",
    "prepare_texture_modes.py",
    "verify_texture_modes.py",
    "patch_replacement_alpha_tracking.py",
    "verify_replacement_alpha_tracking.py",
    "patch_legacy_opacity.py",
    "verify_legacy_opacity.py",
    "patch_metal_legacy_opacity.py",
    "verify_metal_legacy_opacity.py",
    "patch_upstream_gs_efficiency.py",
    "verify_upstream_gs_efficiency.py",
    "patch_cover_launch_128111.py",
    "patch_texture_index_cache.py",
    "patch_conservative_gs.py",
    "verify_conservative_gs.py",
    "patch_texture_streaming.py",
    "verify_texture_streaming.py",
    "patch_ncaa_presets.py",
    "verify_ncaa_presets.py",
    "patch_vulkan_samplers.py",
    "verify_vulkan_samplers.py",
    "patch_vulkan_transfers.py",
    "verify_vulkan_transfers.py",
    "test_selective_source.py",
    "patch_core_efficiency.py",
    "verify_core_efficiency.py",
    "patch_vif_pairs.py",
    "verify_vif_pairs.py",
    "patch_fastmem_128.py",
    "verify_fastmem_128.py",
    "verify_fastmem_emit.py",
    "patch_macos_branding.py",
    "patch_macos_texture_settings.py",
    "patch_macos_dependency_downloads.py",
    "verify_replacement_alpha_passthrough.py",
)


def run_script(source: Path, name: str) -> None:
    subprocess.run([sys.executable, "-X", "utf8", str(OVERLAY / "scripts" / name)], cwd=source, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--skip-checks", action="store_true")
    args = parser.parse_args()
    source = args.source.resolve()
    if not (source / "pcsx2/GS/Renderers/HW/GSTextureReplacements.cpp").is_file():
        raise SystemExit("Expected an extracted ARMSX2 source tree")

    patch_files = ("arm64-selective.patch", "oboe-safe-bursts.patch")
    for patch_file in patch_files:
        patch = OVERLAY / "patches" / patch_file
        subprocess.run(
            ["git", "apply", "--check", "--ignore-space-change", "--ignore-whitespace", str(patch)],
            cwd=source,
            check=True,
        )
        subprocess.run(
            ["git", "apply", "--ignore-space-change", "--ignore-whitespace", str(patch)],
            cwd=source,
            check=True,
        )

    checks = {
        "verify_texture_modes.py",
        "verify_replacement_alpha_tracking.py",
        "verify_legacy_opacity.py",
        "verify_metal_legacy_opacity.py",
        "verify_upstream_gs_efficiency.py",
        "verify_replacement_alpha_passthrough.py",
        "verify_conservative_gs.py",
        "verify_texture_streaming.py",
        "verify_ncaa_presets.py",
        "verify_vulkan_samplers.py",
        "verify_vulkan_transfers.py",
        "test_selective_source.py",
        "verify_core_efficiency.py",
        "verify_vif_pairs.py",
        "verify_fastmem_128.py",
        "verify_fastmem_emit.py",
    }
    for name in PATCHES:
        if args.skip_checks and name in checks:
            continue
        run_script(source, name)

    if not args.skip_checks:
        subprocess.run(
            [sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-v"],
            cwd=OVERLAY,
            check=True,
        )
    print("ARMSX2 Extended macOS overlay applied")


if __name__ == "__main__":
    main()
