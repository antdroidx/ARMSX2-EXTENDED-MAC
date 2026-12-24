# Mac 0.2.7 build record — 24 December 2026 UTC

The Android Extended 0.2.7 engine has been ported to the native Apple Silicon desktop build. The updated application compiled and passed native tests. A corrected packaging run is still required before a 0.2.7 Mac download is available.

## Verified engine build

[Run 51467447686](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/actions/runs/51467447686) tested Mac overlay commit `e35d4428f86f998ed4d4d4010a862664b4df6542`, using Android overlay `5dca560600b9a52d02e95ef746d92fc1f01eb929` and the pinned ARMSX2 source in `SOURCE_LOCK.json`.

- Full native ARM64 application and GS runner compilation passed, including the Metal shaders and Qt texture-method selector.
- CTest reported 100% of six tests passed. The explicit native recompiler run passed all 1,974 tests.
- The overlay regressions passed for legacy/current texture hashing, Vulkan/OpenGL/Metal opacity factors, async alpha metadata, texture index/streaming behavior, samplers/transfers, VIF and 128 MB fastmem.
- The production palette/pipeline lookup harness passed 40,000 randomized operations under ASan/UBSan.
- Existing folder memory-card geometry is preserved, matching the Android 0.2.7 repair.

## Packaging correction and infrastructure blocker

The first run failed **after** compilation and tests, at an additional architecture check whose `lipo` arguments were in the wrong order. The corrected command is:

```sh
lipo "$APP_PATH/Contents/MacOS/$EXECUTABLE" -verify_arch arm64
```

The correction is committed. The workflow also saves dependency/compiler caches before packaging and builds the large dependencies for ARM64 only. These updated build/packaging steps still need a completed runner execution.

The [macOS 26 retry](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/actions/runs/51479607406) and [macOS 15 fallback](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/actions/runs/51482585903) each timed out during runner allocation after 15 minutes. Neither executed a build step; GitHub reported that a hosted runner could not acquire the job after multiple attempts. The workflow supports both runner images and retains all test and signing gates before publication.

Check the [publishing workflow](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/actions/workflows/build-macos.yml) and [releases](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/releases) for subsequent attempts. The old `0.1.0-preview` download is the RC4-based build, not the updated 0.2.7 engine.

## Remaining acceptance

The new archive, checksum, bundle metadata and linked-library layout must be verified after a successful packaging run. Physical M1–M5 Metal rendering/gameplay, controller and save/load acceptance remains unverified. No Mac FPS improvement is claimed. No game, BIOS or texture-pack assets were included in CI or published.
