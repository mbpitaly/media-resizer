<a id="readme-top"></a>

<!-- PROJECT SHIELDS -->
[![Python][python-shield]](https://www.python.org/downloads/release/python-3119/)
[![Platform][platform-shield]](#)
[![License][license-shield]][license-url]
[![Version][version-shield]](#)

<br />
<div align="center">
  <h1 align="center">MBP's Media Resizer</h1>
  <p align="center">
    Resize photos (JPEG/HEIC) and videos (H.264/H.265) in batch with live progress — a polished, single-window tkinter tool.
    <br />
    <a href="#getting-started"><strong>Explore the docs »</strong></a>
    <br />
    <br />
    <a href="#usage">View Usage</a>
    ·
    <a href="https://github.com/matteobarni/media-resizer/issues/new?labels=bug&template=bug_report.md">Report Bug</a>
    ·
    <a href="https://github.com/matteobarni/media-resizer/issues/new?labels=enhancement&template=feature_request.md">Request Feature</a>
  </p>
</div>

<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li><a href="#about-the-project">About The Project</a></li>
    <li><a href="#features">Features</a></li>
    <li><a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#building-from-source">Building From Source</a></li>
    <li><a href="#project-layout">Project Layout</a></li>
    <li><a href="#authors">Authors</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

<!-- ABOUT THE PROJECT -->
## About The Project

MBP's Media Resizer is a single-file tkinter GUI that shrinks batches of photos and videos in one pass, with a live progress bar showing percent done, MB processed, current throughput and ETA.

- **Image Mode** — re-encode to a target megapixel count with a chosen JPEG quality and output format, while preserving the EXIF and ICC profile.
- **Video Mode** — downscale to a target resolution using a quality-driven bitrate, with H.264 or H.265 encoding via ffmpeg and metadata cloned from the source.

It was built by Matteo Barni with Layla, his Internal AI Agent (2026), to make resizing fast and fully autonomous: pick files, pick a target, start, done.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- FEATURES -->
## Features

### Image Mode
- **Target megapixels** — resizes to an exact megapixel target, no more guessing dimensions
- **JPEG quality 1–100** — full control over the compression/quality tradeoff
- **Output JPEG or HEIC** — including reading and writing Apple HEIC/HEIF via pillow-heif
- **Preserves EXIF + ICC profile** — color and metadata survive the re-encode
- **LANCZOS resampling** — high-quality downscale for sharp results

### Video Mode
- **Target 2160p / 1080p / 720p / 480p** — one-click resolution downscale
- **Quality presets** — Super High / High / Medium / Low, each mapped to a per-resolution bitrate
- **H.264 or H.265** — pick the codec (via libx264 / libx265 in ffmpeg)
- **Metadata preserved** — `-map_metadata` clones global and per-stream tags
- **Bitrate tables per resolution** — sensible defaults chosen for every target:

| Resolution | Super High | High | Medium | Low |
|------------|-----------|------|--------|-----|
| 2160p | 25000k | 10000k | 6000k | 2000k |
| 1080p | 10000k | 6000k | 3000k | 1500k |
| 720p | 7000k | 5000k | 2000k | 1000k |
| 480p | 4000k | 3000k | 1500k | 500k |

### Both modes
- **Live progress bar** — `% | MB / total MB | MB/s | ETA`, refreshed twice a second
- **Per-file progress** — the current filename and bytes written shown in real time
- **Cancel support** — abort mid-run; ffmpeg is killed and partial output removed
- **Unique output filenames** — collisions auto-increment (`_1`, `_2`, …) instead of overwriting
- **Optional 'Resized' subfolder** — keep originals pristine
- **Preserved file dates** — modified and created timestamps cloned onto outputs

### Built With

- [Python 3.11](https://www.python.org/) + [tkinter/ttk](https://docs.python.org/3/library/tkinter.html)
- [Pillow](https://python-pillow.org/) — image resampling
- [pillow-heif](https://pypi.org/project/pillow-heif/) — HEIC/HEIF support
- [ffmpeg](https://ffmpeg.org/) — video encoding
- [win32_setctime](https://pypi.org/project/win32-setctime/) — file creation-date cloning
- [PyInstaller](https://pyinstaller.org/) — standalone exe packaging

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- GETTING STARTED -->
## Getting Started

### Prerequisites

- **Windows 10/11** (tkinter comes with the official Python installer; the packaged exe needs nothing)
- **ffmpeg** on `PATH` for **Video Mode** only (Image Mode needs no ffmpeg)

### Installation

**Option A — installer (Windows)**

Download `MBPs_Media_Resizer_Setup.exe` from the [Releases](https://github.com/matteobarni/media-resizer/releases) page and run it. The installer bundles **ffmpeg**, so video mode works out of the box — no separate ffmpeg install needed.

**Option B — from source**

```sh
# 1. Clone
git clone https://github.com/matteobarni/media-resizer.git
cd media-resizer

# 2. Install the runtime dependencies
python -m pip install pillow pillow-heif win32_setctime

# 3. Run
python resizer.pyw
```

For Video Mode, make sure `ffmpeg` is available on `PATH`.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- USAGE -->
## Usage

1. Launch `MBPs_Media_Resizer.exe` — the window opens centered.
2. Pick **Image Mode** or **Video Mode**.
3. **Image Mode**: set Target Megapixels, Quality (1–100), and Output Format (JPEG or HEIC).
4. **Video Mode**: set Target Resolution, Quality Preset, and Codec (H.264 or H.265).
5. Choose the **Output Folder** (optionally tick *Create 'Resized' subfolder*).
6. Click **1. Select Media** and choose your files.
7. Click **2. Start**.

The progress bar shows `% | MB / total MB | MB/s | ETA` and the current filename as each file is processed. **Cancel** stops after the current file and removes any partial output.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- BUILDING -->
## Building From Source

```sh
# Python 3.11
python -m pip install pillow pillow-heif win32_setctime pyinstaller

# Build the standalone exe
python -m PyInstaller --onefile --windowed \
  --icon icon.ico \
  --name MBPs_Media_Resizer \
  resizer.pyw
```

Notes:
- `--windowed` + `CREATE_NO_WINDOW` on every subprocess call — no console popups when ffmpeg runs.
- The icon must always be passed via `--icon`, or PyInstaller silently embeds its generic icon.
- Worker threads never touch tkinter directly; all UI traffic goes through the main thread via `root.after(...)`.

A CI workflow (`.github/workflows/build.yml`) builds the exe automatically on version tags and attaches it to the release.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- LAYOUT -->
## Project Layout

```
media-resizer/
├── MBPs_Media_Resizer.exe   # prebuilt Windows binary (PyInstaller onefile)
├── resizer.pyw              # full source (single file)
├── icon.ico                 # app icon
├── .github/
│   ├── ISSUE_TEMPLATE/      # bug report + feature request templates
│   └── workflows/build.yml  # Windows exe build on tag
├── CHANGELOG.md
├── SECURITY.md
├── LICENSE                  # MIT
└── README.md
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- AUTHORS -->
## Authors

- **Matteo Barni** ([@matteobarni](https://github.com/matteobarni)) — idea, design and direction: what the app does, how it looks, what ships.
- **Layla** ([@layla-matteobarni](https://github.com/layla-matteobarni)) — Matteo's Internal AI Agent: writes, tests and maintains the code.

From November 2026 every commit is authored by Layla and co-authored by Matteo, so the history shows both.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- CONTRIBUTING -->
## Contributing

Contributions are what make the open-source community such an amazing place. Any contributions you make are **greatly appreciated**.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

Please use the [issue templates](https://github.com/matteobarni/media-resizer/issues/new/choose) for bugs and feature requests, and check [CHANGELOG.md](CHANGELOG.md) before opening PRs.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- LICENSE -->
## License

Distributed under the MIT License. See [LICENSE](LICENSE) for more information.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- ACKNOWLEDGMENTS -->
## Acknowledgments

- [Pillow](https://python-pillow.org/) — image resampling
- [pillow-heif](https://github.com/jdcloud-cn/pillow-heif) — HEIC/HEIF support
- [ffmpeg](https://ffmpeg.org/) — video encoding
- [Best-README-Template](https://github.com/othneildrew/Best-README-Template) — README structure
- [Img Shields](https://shields.io/) — badges

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- MARKDOWN LINKS -->
[python-shield]: https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python&logoColor=white
[platform-shield]: https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white
[license-shield]: https://img.shields.io/badge/License-MIT-green?style=for-the-badge
[license-url]: LICENSE
[version-shield]: https://img.shields.io/badge/Release-v1.0.0-purple?style=for-the-badge
