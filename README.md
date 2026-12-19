# Sikumon

**A Hebrew-first desktop meeting assistant with local speech-to-text and evidence-grounded AI analysis.**

![Sikumon showing a Hebrew meeting summary](docs/portfolio/screenshots/01-hero-summary.png)

Sikumon turns Hebrew meeting recordings into an editable, timestamped transcript on the user's
computer. When requested, it sends transcript-related text—not audio—to OpenAI and returns a
structured Hebrew summary, decisions, and action items linked to their exact transcript evidence.

## Key features

- Import Hebrew meeting audio and transcribe it locally with faster-whisper and an Ivrit.ai model.
- Review and edit RTL transcript segments with stable timestamps.
- Copy the full transcript or export it as UTF-8 TXT/SRT.
- Generate a Hebrew summary, decisions, and action items through the OpenAI Responses API.
- Navigate from a decision or task to the supporting transcript segment.
- Keep meetings, transcripts, analyses, and operation state in local SQLite storage.
- Use the standalone Windows installer or build a standalone macOS application.

## Privacy and local-first architecture

> Your audio stays on your computer.  
> Speech-to-text is performed locally.  
> Only transcript-related text is sent to OpenAI when AI analysis is requested.

Local transcription, transcript editing, export, and previously saved meeting review work without
an OpenAI request. AI analysis requires internet access and an OpenAI API key, stored through
`keyring` in Windows Credential Manager or macOS Keychain. The key is not stored in SQLite.

See [privacy details](docs/portfolio/privacy.md) and the
[architecture overview](docs/portfolio/architecture.md).

## Screenshots

| Transcript and export | Action items and evidence |
| --- | --- |
| ![Editable Hebrew transcript with copy and export controls](docs/portfolio/screenshots/02-transcript-and-export-controls.png) | ![Hebrew action items linked to transcript evidence](docs/portfolio/screenshots/05-action-items-and-evidence.png) |

More: [portfolio screenshots](docs/portfolio/screenshots/).

## Tech stack

Python 3.12, PySide6, faster-whisper, Ivrit.ai, CTranslate2, SQLite, SQLAlchemy,
Pydantic, OpenAI Responses API, keyring, PyInstaller,
Inno Setup, pytest, Ruff, and MyPy.

## Installation

The Windows packaging workflow produces `dist/SikumonSetup.exe` for 64-bit Windows. As of
15 November 2026, this repository has no published GitHub Release or public installer download.
Use the source setup below; the [packaging and validation notes](docs/portfolio/release-notes.md)
describe the previously tested installer build. That build is unsigned, so Windows SmartScreen
may display **Unknown Publisher**. The local STT model is downloaded separately and is not
embedded in the installer.

### Run from source

Requirements: Windows x64, Python 3.12, Git, and `ffprobe.exe` from an FFmpeg distribution
available on `PATH`. The application uses ffprobe to inspect MP3, M4A, FLAC, AAC, and MP4 files;
without it, only WAV has a built-in inspection fallback. You can find FFmpeg builds through the
[official download page](https://ffmpeg.org/download.html). Verify that `ffprobe -version` works
in the terminal before importing audio.

Run in PowerShell:

```powershell
git clone https://github.com/shibumi2906/Sikumon.git
cd Sikumon
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[analysis,transcription,dev]"
ffprobe -version
python -m sikumon.main
```

On first use, download the local speech-to-text model through the application's model controls.
This needs internet access and disk space. Once the model is installed, local transcription
does not require an OpenAI key. Optional AI analysis requires your own key and network access.

## macOS

Builds target macOS 15 and later on Apple Silicon (`arm64`) and Intel (`x86_64`).
Use Python 3.12 for the architecture you want to build, and install FFmpeg on the build
machine. For example, with Homebrew and Python 3.12 already available:

```bash
brew install ffmpeg
python3.12 -m venv .build-venv
.build-venv/bin/python -m pip install ".[analysis,transcription,packaging]"
bash packaging/build-macos.sh
```

The script produces `dist/macos-<architecture>/Sikumon.app` and a
`dist/SikumonSetup-mac-<architecture>.dmg` installer. Open the disk image and drag
Sikumon into Applications. The app bundles Python and the media tools. Meetings, models,
the database, and logs live in `~/Library/Application Support/Sikumon`.
If the local speech-to-text model is missing, the macOS app starts downloading it
when it opens. Download progress and cancellation are available in Settings.

The **Build macOS app** GitHub Actions workflow runs tests and builds both installers
as downloadable artifacts. Builds use ad-hoc signing and have no Developer ID signature
or Apple notarization, which can affect opening a downloaded copy.

To run directly from source, use the same Python and FFmpeg installation and run
`.build-venv/bin/python -m sikumon.main`.

## Demo

The [45–90 second demo script](docs/portfolio/demo-script.md) covers import, local transcription,
editing, AI analysis, evidence navigation, and transcript export.

## Testing and quality

The project uses pytest for unit/integration/smoke coverage, Ruff for linting, and strict MyPy for
the application package. The packaged and installed executable is also validated separately,
including launch, saved transcript access, copy/export, analysis views, settings, and clean exit.

## Status and limitations

Portfolio version **0.1.0** has a tested standalone Windows build. A public installer release
has not yet been published.
Speaker diarization is intentionally omitted in v0.1.0 to keep local transcription lightweight
and compatible with CPU-only systems. Other limitations:
Hebrew-first UI/workflow; the local STT model requires disk space and an initial
internet connection; OpenAI analysis requires a user-supplied API key and network access; the
installer is not code-signed.

See the [portfolio overview](docs/portfolio/project-overview-en.md) and
[release notes](docs/portfolio/release-notes.md).
