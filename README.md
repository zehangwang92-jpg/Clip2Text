# Clip2Text

**Turn a recording into a searchable Markdown note on your Mac.**

[简体中文](README.zh-CN.md) · [Example output](examples/demo.md) · [MIT](LICENSE)

Clip2Text keeps speech and visible text in separate, timestamped sections.
Drop the resulting file into Obsidian or open it in any text editor.
Processing runs locally. No account, API key, or generative summary is involved.

```text
Transcript
[00:00] Today we are learning how to turn speech into searchable notes.

Screen text
[00:00] LOCAL NOTES 2026
```

## Quick start

Use an **Apple silicon Mac** with Xcode Command Line Tools. If needed, run
`xcode-select --install` and finish the macOS installer. For audio and video,
install [Homebrew](https://brew.sh/) and run `brew install uv ffmpeg`.

1. [Download the source ZIP](https://github.com/zehangwang92-jpg/Clip2Text/archive/refs/heads/main.zip) and extract it.
2. Double-click **Clip2Text.command** in the extracted folder. Choose a local file, then an output folder. For Obsidian, select a folder inside your vault.
3. Wait for the folder to open. Try [study.txt](examples/study.txt) first. Existing notes are kept and duplicates receive a numbered suffix.

The launcher opens Terminal and uses native macOS file pickers. If macOS blocks
the downloaded script, review the source and use the CLI below. Text and image
imports use the system Python and never load Whisper.

## Command line

From the project folder, choose any of these commands.

```sh
/usr/bin/python3 -m clip2text examples/study.txt
/usr/bin/python3 -m clip2text slide.png -o output
uv run --no-project --python 3.13 --with mlx-whisper==0.4.3 python -m clip2text lecture.mov interview.m4a -o output
```

To install the command with uv, use `uv tool install --python 3.13 .` and run
`clip2text --help`. You can pass multiple files. A failure leaves the other
files in the batch eligible for conversion and returns a nonzero exit code.

| Option | Behavior |
|---|---|
| `-o DIRECTORY` | Write Markdown here. Defaults to `./output`. |
| `--frames 12` | Sample up to 12 video frames by default, at most 60. Set 0 to skip OCR. |
| `--language zh` | Set the speech language. Default is automatic detection. |
| `--model PATH` | Local MLX Whisper directory or a trusted Hugging Face model ID. The launcher also reads `CLIP2TEXT_MODEL`. |

## Inputs and limits

- **Video** · MP4, M4V, MOV, MKV, WebM. FFmpeg decodes the first audio track and samples the first video stream. OCR samples are evenly spaced, roughly one per five seconds up to the cap. Consecutive identical screens collapse into one entry.
- **Audio** · MP3, M4A, WAV, AIFF, FLAC. Timestamps use elapsed minutes and seconds.
- **Images** · PNG, JPEG, HEIC, TIFF. Apple Vision is configured for simplified Chinese and English. An image yields its own note.
- **Articles** · UTF-8 TXT or Markdown. Source text is placed inside a code block so embedded links and HTML stay inert. No web scraping or account access.

Short subtitles can fall between samples. OCR reads visible words only. Check names,
numbers, unusual terms and silence against the source. Longer recordings need
temporary disk space for mono audio. Empty results do not produce notes.

## Privacy and dependencies

The first media run may download Python, packages and
[Whisper Small for MLX](https://huggingface.co/mlx-community/whisper-small-mlx).
Allow time for these downloads and the first Vision run. For offline use,
prepare dependencies in advance and specify a local model directory.
Media stays local to Clip2Text. A synced output folder may upload notes
according to your own sync settings.

The [MIT license](LICENSE) covers the code in this repository. Model weights,
[MLX Whisper](https://github.com/ml-explore/mlx-examples/tree/main/whisper),
[FFmpeg](https://ffmpeg.org/) and Apple frameworks are separate dependencies.
Use material you have permission to process.

[Contributing and tests](CONTRIBUTING.md) · [Security](SECURITY.md)
