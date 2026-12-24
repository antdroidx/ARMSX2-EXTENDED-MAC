# Mac 0.2.7 build record — 24 December 2026 UTC

The native Apple Silicon build is now published as [0.2.7-preview.1](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/releases/tag/v0.2.7-preview.1). [Publishing run 51485270199](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/actions/runs/51485270199) passed every build, test, signing, packaging and release step.

The downloaded release was independently verified: SHA-256 `a306e766978a5b0580cf28f6c7d1138f313e17bca9345a11116a7023efc8a770`, 35 Mach-O files containing ARM64 code, 52 library references without build-runner paths, bundle version 0.2.7 and matching source-lock metadata. The highest encoded binary minimum is macOS 11.0; gameplay on that OS version has not been tested.

The following sections record the earlier build and infrastructure failures, which the successful publishing run supersedes.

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

The correction is committed. The workflow also saves dependency/compiler caches before packaging and builds the large dependencies for ARM64 only. These updated build/packaging steps subsequently passed in the successful publishing run.

The [macOS 26 retry](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/actions/runs/51479607406) and [macOS 15 fallback](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/actions/runs/51482585903) each timed out during runner allocation after 15 minutes. Neither executed a build step; GitHub reported that a hosted runner could not acquire the job after multiple attempts. The workflow supports both runner images and retains all test and signing gates before publication.

Check the [publishing workflow](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/actions/workflows/build-macos.yml) and [releases](https://github.com/antdroidx/ARMSX2-EXTENDED-MAC/releases) for subsequent attempts. The old `0.1.0-preview` download is the RC4-based build, not the updated 0.2.7 engine.

## Remaining acceptance

The new archive, checksum, bundle metadata and linked-library layout have been independently verified. Physical M1–M5 Metal rendering/gameplay, controller and save/load acceptance remains unverified. No Mac FPS improvement is claimed. No game, BIOS or texture-pack assets were included in CI or published.
