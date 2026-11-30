# Radiscale Pro — Microsoft Store (MSIX)
This pipeline is separate from the existing portable EXE and Android rolling release. It does not publish or replace any Release assets. The native Python/Tk application, bundled FFmpeg and GPU engine remain unchanged. MSIX installs per user, targets Windows Desktop x64, Windows 10 version 2004 (19041) or newer. Package version 1.4.0.0 corresponds to application v0.4.0; increase monotonically for updates.

## Account steps (cannot be done through GitHub)
1. In Microsoft Partner Center use the MSIX/PWA product type, not EXE/MSI. If an existing reservation prevents creating it, contact Store support or transfer/release the reservation only after checking the impact; do not delete a submission automatically.
2. Open Product management > Product identity. Copy Package/Identity/Name, Package/Identity/Publisher and Publisher display name exactly. No password, account token or private signing key is needed.
3. Review third-party redistribution obligations in THIRD_PARTY.md; do not assert compliance until verified.
4. Open Actions > Radiscale Microsoft Store MSIX > Run workflow; select desktop branch; enable store_submission, provide the three exact identity fields and a unique increasing package version (last component 0). Enable license_review_complete only after the review is actually done.
5. Download the Radiscale-Store-MSIX artifact from a successful run, extract RadiscalePro.msix and upload it on the MSIX Packages page. The unsigned submission package is intended for Store signing, not ordinary direct installation.
6. Run Windows App Certification Kit on a test build on Windows 10/11, test real GPU/CPU rendering, file open/save, Unicode paths, permissions, install/update/uninstall and accessibility. Verify the public privacy URL in a signed-out browser; submit for certification only after all checks.
7. Microsoft signs and hosts MSIX after approval. No CA-trusted certificate needs to be purchased for this route. The separately distributed portable EXE remains unsigned.

## Certification notes
Radiscale Pro is a packaged classic desktop application. The runFullTrust capability is needed for local Win32 UI, launching bundled FFmpeg/FFprobe child processes, accessing user-selected media and output folders, and hardware video encoding. No administrator elevation, installed third-party drivers, or NT services are required by the application itself. Compatible GPU drivers are required for GPU encoding; CPU encoding is supported. All media processing is local. No account or remote analytics. No generative AI model. GPU and HDR support depend on hardware, driver and input format.

## Listing text (English)
Radiscale Pro is a local video enhancement and conversion application. Adjust video resolution, frame rate, bitrate, codec, color and audio processing. Use compatible NVIDIA, AMD or Intel hardware encoders, or select CPU processing. Supports batch processing, preview, progress display, and configurable output folders. Advanced HDR modes are experimental; hardware acceleration depends on the device and drivers. No neural AI upscaling model is included.

Privacy policy: https://github.com/radmela5461/Radiscale-Pro/blob/main/README.md
Preferred Pages URL (verify public access before use): https://radmela5461.github.io/Radiscale-Pro/
Languages: English, Turkish, Japanese, Simplified Chinese, Korean, Russian, German, Arabic, French, Italian, Spanish, Portuguese. Basic translations; technical diagnostics may remain English/Turkish.

CI uses a distinct local test identity and ephemeral self-signed certificate to test package installation and activation. It does not publish that certificate, does not change trust settings on users' devices, and does not claim Microsoft certification. The test branch run produces validation reports only; actual Store candidate requires real identity and the redistribution review gate.
