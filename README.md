# Radiscale-Pro-

Android ARM64 video processing prototype v0.4, intended for POCO X6 Pro 5G. Not a validated release.

## APK
GitHub Actions > Build Radiscale APK > successful run > Artifacts > Radiscale-Pro-APK. Extract the debug-signed APK. This is not a release signing key. The build requires internet to resolve Gradle and the FFmpegKit AAR. No network permission or Termux is needed by the intended app; the engine is bundled at build time and checked on first launch.

## Features in source
720p–8K; 60/90/120 fps; target 15–1000 Mbps; aspect-ratio-aware Lanczos resizing; motion interpolation; H.264/H.265; OLED/AMOLED color profiles and themes; 10-language basic UI; audio denoise/normalization/limiting; multiple video selection; foreground service; DCIM/radiscale output.

## Limitations
Android compile/runtime and POCO performance still need validation. HDR10 is experimental SDR-to-PQ conversion, not restoration of true HDR. HDR10+, HLG, HDR source handling, hardware encoding, thermal protection, full technical-error localization and persistent render history are incomplete. 8K/120 fps and 1000 Mbps are not guaranteed. Some FFmpeg filters may not be available in the Android build. Target bitrate is not a guaranteed actual bitrate. First startup verifies the bundled engine rather than downloading executable code.

FFmpegKit dependency: https://central.sonatype.com/artifact/dev.ffmpegkit-maintained/ffmpeg-kit-full-gpl/8.1.7 . GPL distribution obligations must be satisfied before distributing APKs to others.
