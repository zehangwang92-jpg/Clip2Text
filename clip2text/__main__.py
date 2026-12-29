"""Convert local files to independent Markdown notes."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

IMAGES = {".png", ".jpg", ".jpeg", ".heic", ".tif", ".tiff"}
MEDIA = {".mp4", ".m4v", ".mov", ".mkv", ".webm", ".mp3", ".m4a", ".wav", ".aiff", ".flac"}
MODEL = "mlx-community/whisper-small-mlx"


def stamp(seconds):
    minutes, seconds = divmod(max(0, int(seconds)), 60)
    return f"[{minutes:02}:{seconds:02}]"


def literal(text):
    # Keep extracted content inert, even when it contains Markdown or HTML.
    fence = "~" * max([3] + [len(run) + 1 for run in re.findall(r"~+", text)])
    return f"{fence}text\n{text.rstrip()}\n{fence}"


def run(*args):
    return subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          check=True, text=True).stdout


def ocr(paths):
    script = Path(__file__).with_name("ocr.swift")
    return json.loads(run("/usr/bin/swift", script, *paths))


def speech(path, model, language):
    import mlx_whisper
    result = mlx_whisper.transcribe(str(path), path_or_hf_repo=model,
                                    language=language, temperature=0.0,
                                    condition_on_previous_text=False)
    return "\n".join(f"{stamp(seg['start'])} {seg['text'].strip()}"
                     for seg in result["segments"] if seg["text"].strip())


def screen_text(seconds, pages):
    previous = None
    lines = []
    if len(seconds) != len(pages):
        raise ValueError("Incomplete OCR result")
    for sec, page in zip(seconds, pages):
        text = " ".join(page).strip()
        if text and text != previous:
            lines.append(f"{stamp(sec)} {text}")
        previous = text
    return "\n".join(lines)


def media(path, opts, tmp):
    args = ("-v", "error", "-protocol_whitelist", "file,pipe")
    data = json.loads(run("ffprobe", *args, "-show_entries",
                          "stream=codec_type:stream_disposition=attached_pic:format=duration",
                          "-of", "json", path))
    streams = {s["codec_type"] for s in data.get("streams", [])
               if not s.get("disposition", {}).get("attached_pic")}
    command = ("ffmpeg", "-nostdin", *args)
    sections = []
    if "audio" in streams:
        wav = tmp / "speech.wav"
        run(*command, "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", "16000", wav)
        sections.append(("Transcript", speech(wav, opts.model, opts.language)))
    if "video" in streams and opts.frames:
        duration = float(data["format"]["duration"])
        count = min(opts.frames, max(1, math.ceil(duration / 5)))
        times = [i * duration / count for i in range(count)]
        images = []
        for i, sec in enumerate(times):
            frame = tmp / f"{i}.png"
            run(*command, "-ss", str(sec), "-i", path, "-map", "0:V:0",
                "-frames:v", "1", "-vf", "scale=min(1600\\,iw):-2", frame)
            if not frame.is_file():
                raise ValueError("Frame unavailable. Try --frames 0 for audio only.")
            images.append(frame)
        sections.append(("Screen text", screen_text(times, ocr(images))))
    return sections


def convert(path, opts):
    path = path.expanduser().resolve(strict=True)
    if not path.is_file():
        raise ValueError("Expected a local file")
    ext = path.suffix.lower()
    if ext in {".txt", ".md"}:
        sections = [("Source text", path.read_text(encoding="utf-8-sig"))]
    elif ext in IMAGES:
        sections = [("Image text", "\n".join(ocr([path])[0]))]
    elif ext in MEDIA:
        with tempfile.TemporaryDirectory(prefix="clip2text-") as folder:
            sections = media(path, opts, Path(folder))
    else:
        raise ValueError("Unsupported extension")
    if not any(text.strip() for _, text in sections):
        raise ValueError("No text found. Check the audio or enable frame OCR.")
    title = re.sub(r"[^\w .()-]", "_", path.stem).strip(" .") or "Untitled"
    body = [f"# {title}"]
    for heading, text in sections:
        if text.strip():
            body.extend([f"## {heading}", literal(text)])
    body.append("## My notes\n")
    dest = opts.output.expanduser()
    dest.mkdir(parents=True, exist_ok=True)
    for n in range(1, 10001):
        suffix = "" if n == 1 else f" ({n})"
        out = dest / f"{title[:70]}{suffix}.md"
        try:
            with out.open("x", encoding="utf-8") as note:
                note.write("\n\n".join(body))
            return out
        except FileExistsError:
            continue
    raise FileExistsError("Too many notes with this title")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("output"))
    parser.add_argument("--language", help="Whisper language code, e.g. zh or en")
    parser.add_argument("--model", default=os.environ.get("CLIP2TEXT_MODEL", MODEL),
                        help="Local MLX Whisper directory or Hugging Face model ID")
    parser.add_argument("--frames", type=int, default=12, help="OCR sample limit, 0 disables")
    opts = parser.parse_args(argv)
    if not 0 <= opts.frames <= 60:
        parser.error("--frames must be between 0 and 60")
    failed = False
    for path in opts.files:
        try:
            print(convert(path, opts))
        except Exception as exc:
            print(f"{path.name}: {exc}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
