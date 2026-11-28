# Radiscale-Pro-

Android video processing prototype v0.7.1 for multiple manufacturers and Android 8.0+ (API 26), arm64-v8a and x86_64; no phone-model restriction. Not a validated release.

## APK
Download the versioned debug-signed APK directly from [GitHub Releases](https://github.com/radmela5461/Radiscale-Pro-/releases) once publishing succeeds. GitHub Actions also retains a ZIP artifact. Main-branch CI publishes a prerelease for each new three-part Android versionName after successful tests, signature and ABI checks; existing releases are preserved. This is not a release signing key. The build requires internet to resolve Gradle and the FFmpegKit AAR. No network permission or Termux is needed by the intended app; the engine is bundled at build time and checked on every launch.

## Features in source
720p–8K; 60/90/120 fps; target 15–1000 Mbps; aspect-ratio-aware Lanczos resizing; motion interpolation; H.264/H.265; OLED/AMOLED color profiles and themes; 10-language basic UI; audio denoise/normalization/limiting; multiple video selection; foreground service; DCIM/radiscale output.

## Limitations
Android runtime and per-device performance still need validation. HDR10 is experimental SDR-to-PQ conversion, not restoration of true HDR. HDR10+, HLG, HDR source handling, hardware encoding, 32-bit ABI builds, thermal protection, full technical-error localization and persistent render history are incomplete. 8K/120 fps and 1000 Mbps are not guaranteed. Some FFmpeg filters may not be available in the Android build. Target bitrate is not a guaranteed actual bitrate. Startup verifies the bundled engine rather than downloading executable code.

FFmpegKit dependency: https://central.sonatype.com/artifact/dev.ffmpegkit-maintained/ffmpeg-kit-full-gpl/8.1.7 . GPL distribution obligations must be satisfied before distributing APKs to others.

## Device profiles
Automatic chipset detection (SoC strings and hardware identifiers), RAM and CPU count, with Qualcomm, MediaTek, Exynos, Tensor, Kirin, UNISOC, XRING, Tegra, Intel, AMD, Rockchip, Allwinner, Amlogic, Broadcom, Marvell, Leadcore, TI OMAP and generic profiles. Automatic, economical, balanced, turbo and quality modes tune FFmpeg thread budgets and presets. MediaCodec capabilities are informational only; rendering remains software. Family settings are conservative heuristics, not measured optimizations. Android 8–9 uses explicit storage permission and legacy DCIM save, Android 10+ uses MediaStore. 32-bit native libraries are not supplied by the current Maven artifact and require a separate source build. CI checks actual native libraries in APK and tests classifier and thread limits.

## Engine Manager v0.6.0
Every launch checks FFmpeg and FFprobe, including rooted devices, without invoking root or trusting global binaries. A full filter/encoder inventory and tiny encoding self-test runs once per installation/OS fingerprint and after manual recheck. Healthy engine: no internet/download. Failed engine on supported ABI: once per installation/fingerprint, opens the exact official APK download URL in the user's browser. Private GitHub access requires sign-in; Android installation approval and compatible signing are still required. Manual repair opens Releases and manual recheck is available. No silent installation, embedded credentials, arbitrary native code loading, or support for missing 32-bit ABIs. Root modifications can invalidate the operating system's guarantees. Runtime recovery still needs device tests.

## v0.7.0 – dashboard and media fix
Native cyan dashboard with vector launcher icon, real source thumbnail/metadata, FPS/bitrate/progress rings, resolution/FPS chips and 15–1000 Mbps slider. Requests Android video-only media access on first start; the SAF document picker remains available if permission is declined. Separates engine readiness from source selection and render status. Core startup tests actually encode a small MP4 and probe it; optional filters are independently checked, and unavailable features report their name. If motion interpolation is unavailable the user can explicitly switch to frame duplication. No AI/GPU acceleration or artificial health percentages are advertised. CI includes an x86_64 Android emulator encoding smoke test before release; physical device tests remain necessary.

## v0.7.1 – selection fix
Replaced hidden Spinner-backed choices with synchronous visible ChoiceBar controls. Resolution, FPS, codec, color and audio bitrate update selected appearance and save immediately. FPS gauge and render Intent read the same state. Existing jobs retain their submitted settings; changes apply to the next job. Instrumentation tests click all five groups and check state, visual selection, persisted values, FPS gauge and submitted parameters.
