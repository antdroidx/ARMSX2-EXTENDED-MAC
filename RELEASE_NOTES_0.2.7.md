# ARMSX2 Extended for Apple Silicon 0.2.7-preview.1

Updates the earlier RC4-based Mac preview with the Android Extended 0.2.7 engine fixes.

- Apply the Legacy replacement opacity rule to native Metal as well as Vulkan/OpenGL. It bounds the color interpolation multiplier for the same selected blend states as Android, preserving sampled alpha, alpha tests and framebuffer alpha. The old size-based atlas pixel conversion is disabled.
- Update live texture-source alpha ranges together with asynchronous replacement texture swaps.
- Cache repeated expanded-palette lookups, including the Metal renderer. Carry the Android Vulkan pipeline-cache and once-per-presentation VMA changes for builds that enable Vulkan.
- Expose Auto, Legacy and Current texture replacement modes in the Qt graphics settings, with global and per-game persistence. Auto selects Legacy for NCAA Football 06 / NEXT (`SLUS-21214`).
- Preserve existing folder memory-card geometry, matching Android 0.2.7. The former Mac overlay's forced 64 MB capacity is removed; opening a card does not resize it.
- Retain the native ARM64 recompilers, Mac fastmem fault handling, 128 MB EE RAM and existing texture index/streaming patches.

The application is a native Apple Silicon macOS build using the desktop Qt interface and Metal renderer. Android's interface and custom Turnip driver support are platform-specific and are not part of this Mac build.

The workflow runs production-body host regressions, cache lifetime checks under ASan/UBSan, texture/fastmem tests, native ARM64 compilation (including Metal shaders), and recompiler tests. Compilation and these regressions do not establish correct GPU rendering or gameplay on physical Macs. Test the NEXT title screen, uniform numbers, logos and controller graphic, plus gameplay, save/load and repeated launch/close with your texture pack. No Mac FPS improvement is claimed.

The preview is ad-hoc signed. Extract the archive and open `ARMSX2 Extended.app`. If macOS blocks it, right-click and choose Open. The release includes a SHA-256 checksum and source-lock metadata. Game data, BIOS and texture packs are user-supplied.
