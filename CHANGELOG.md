# Changelog

All notable changes to MBP's Media Resizer are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-08-12

### Added
- Initial release.
- Image Mode: resize to a target megapixel count, JPEG quality 1–100, output JPEG or HEIC, preserves EXIF + ICC profile, LANCZOS resampling.
- Video Mode: target 2160p/1080p/720p/480p, quality presets (Super High/High/Medium/Low), H.264 or H.265 via ffmpeg, metadata preserved via `-map_metadata`, per-resolution bitrate tables.
- Live progress bar with percent, MB processed, speed (MB/s) and ETA.
- Per-file progress (current filename + bytes written).
- Cancel support — kills ffmpeg and removes partial output.
- Unique output filenames — collisions auto-increment instead of overwriting.
- Optional 'Resized' subfolder.
- Preserved file modified/created dates via win32_setctime.
