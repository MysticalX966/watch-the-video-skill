"""Break a video (URL or local file) into timestamped frames, contact sheets and a transcript,
so an AI model can look at what the video shows and read what it says.

Usage:
  python analyze.py <url-or-file> [--out DIR] [--fps N] [--model NAME] [--device auto|cuda|cpu]
                    [--cookies-from-browser BROWSER]

Writes into DIR (default: $WATCH_THE_VIDEO_DIR/<id> or ~/watch-the-video/<id>):
  video.<ext>, video.info.json   download and metadata (URL only)
  frames/f_0001.jpg ...          one frame per step, 540 px wide
  sheet_01.jpg ...               contact sheets, 6 x 3 frames with timestamps
  transcript.json / .txt         speech with start and end seconds (empty if no audio)
  manifest.md                    overview of everything above
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")


def run(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def check_tools(need_download):
    missing = []
    if not FFMPEG or not FFPROBE:
        missing.append("ffmpeg and ffprobe on PATH (https://ffmpeg.org/download.html)")
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        missing.append("Python package faster-whisper (pip install faster-whisper)")
    if need_download:
        try:
            import yt_dlp  # noqa: F401
        except ImportError:
            missing.append("Python package yt-dlp (pip install yt-dlp)")
    if missing:
        sys.exit("Missing:\n- " + "\n- ".join(missing))


def slug(source):
    m = re.search(r"/(?:reel|reels|p|shorts|video)/([A-Za-z0-9_-]+)", source) or re.search(r"[?&]v=([A-Za-z0-9_-]+)", source)
    if m:
        return m.group(1)
    if Path(source).exists():
        return Path(source).stem
    return hashlib.sha1(source.encode()).hexdigest()[:10]


def default_out(source):
    base = os.environ.get("WATCH_THE_VIDEO_DIR") or Path.home() / "watch-the-video"
    return Path(base) / slug(source)


def download(url, out, cookies):
    import yt_dlp

    opts = {
        "outtmpl": str(out / "video.%(ext)s"),
        "writeinfojson": True,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "format": "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b",
        "merge_output_format": "mp4",
    }
    if cookies:
        opts["cookiesfrombrowser"] = (cookies,)
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])
    videos = [p for p in out.glob("video.*") if p.suffix not in (".json", ".part")]
    if not videos:
        sys.exit("Download failed. For login-only posts try --cookies-from-browser <browser>")
    return videos[0]


def probe(path):
    r = run([FFPROBE, "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", str(path)])
    data = json.loads(r.stdout or "{}")
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    return {
        "duration": float(data.get("format", {}).get("duration", 0) or 0),
        "width": video.get("width"),
        "height": video.get("height"),
        "audio": any(s.get("codec_type") == "audio" for s in streams),
    }


def auto_fps(duration):
    # Keep the frame count readable: about 1 per second for short clips, at most about 90 frames.
    if duration <= 90:
        return 1.0
    return round(90 / duration, 4)


def frames(path, out, fps):
    target = out / "frames"
    target.mkdir(exist_ok=True)
    for old in target.glob("*.jpg"):
        old.unlink()
    run([FFMPEG, "-v", "error", "-y", "-i", str(path), "-vf", f"fps={fps},scale=540:-2", "-q:v", "3", str(target / "f_%04d.jpg")])
    for old in out.glob("sheet_*.jpg"):
        old.unlink()
    stamp = "drawtext=text='%{pts\\:hms}':x=8:y=8:fontsize=26:fontcolor=yellow:box=1:boxcolor=black@0.6"
    tile = f"fps={fps},scale=300:-2,{{}}tile=6x3"
    r = run([FFMPEG, "-v", "error", "-y", "-i", str(path), "-vf", tile.format(stamp + ","), "-q:v", "3", str(out / "sheet_%02d.jpg")])
    if not list(out.glob("sheet_*.jpg")):
        # drawtext needs a font; without one, build the sheets without timestamps.
        print("Timestamp overlay failed, contact sheets have no timestamps:", r.stderr.strip()[:200])
        run([FFMPEG, "-v", "error", "-y", "-i", str(path), "-vf", tile.format(""), "-q:v", "3", str(out / "sheet_%02d.jpg")])
    return sorted(target.glob("*.jpg")), sorted(out.glob("sheet_*.jpg"))


def load_model(name, device):
    from faster_whisper import WhisperModel

    if device in ("auto", "cuda"):
        try:
            return WhisperModel(name or "large-v3", device="cuda", compute_type="float16")
        except Exception as error:  # no GPU or no CUDA runtime
            if device == "cuda":
                raise
            print("No CUDA GPU, using CPU:", str(error)[:200])
    return WhisperModel(name or "small", device="cpu", compute_type="int8")


def transcribe(path, out, model_name, device, has_audio):
    result = {"language": None, "segments": []}
    if has_audio:
        model = load_model(model_name, device)
        try:
            segments, info = model.transcribe(str(path), vad_filter=True, beam_size=5)
            segments = list(segments)  # the generator runs the model; CUDA library errors show up here
        except Exception as error:
            if device != "auto":
                raise
            print("GPU transcription failed, using CPU:", str(error)[:200])
            model = load_model(model_name, "cpu")
            segments, info = model.transcribe(str(path), vad_filter=True, beam_size=5)
            segments = list(segments)
        result["language"] = info.language
        result["segments"] = [{"start": round(s.start, 1), "end": round(s.end, 1), "text": s.text.strip()} for s in segments]
    (out / "transcript.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"[{s['start']:>6.1f}-{s['end']:>6.1f}] {s['text']}" for s in result["segments"]]
    (out / "transcript.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description="Turn a video into frames, contact sheets and a transcript.")
    parser.add_argument("source", help="video URL (Instagram, TikTok, YouTube, X, ...) or local file")
    parser.add_argument("--out", help="output folder (default: $WATCH_THE_VIDEO_DIR/<id> or ~/watch-the-video/<id>)")
    parser.add_argument("--fps", type=float, help="frames per second (default: 1, fewer for long videos)")
    parser.add_argument("--model", help="Whisper model (default: large-v3 on GPU, small on CPU)")
    parser.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"])
    parser.add_argument("--cookies-from-browser", help="browser to read login cookies from, for login-only posts")
    a = parser.parse_args()

    local = Path(a.source)
    check_tools(need_download=not local.exists())
    out = Path(a.out) if a.out else default_out(a.source)
    out.mkdir(parents=True, exist_ok=True)

    meta = {}
    if local.exists():
        video = local
    else:
        video = download(a.source, out, a.cookies_from_browser)
        info = out / "video.info.json"
        if info.exists():
            raw = json.loads(info.read_text(encoding="utf-8"))
            meta = {k: raw.get(k) for k in ("uploader", "channel", "title", "description", "upload_date", "webpage_url")}

    facts = probe(video)
    fps = a.fps or auto_fps(facts["duration"])
    shots, sheets = frames(video, out, fps)
    speech = transcribe(video, out, a.model, a.device, facts["audio"])

    md = [f"# Video: {meta.get('title') or video.name}", ""]
    if meta:
        md += [f"- Source: {meta.get('webpage_url')}", f"- Account: {meta.get('uploader') or meta.get('channel')}", f"- Date: {meta.get('upload_date')}"]
    md += [
        f"- File: {video}",
        f"- Length: {facts['duration']:.1f} s, {facts['width']}x{facts['height']}, audio: {'yes' if facts['audio'] else 'no'}",
        f"- Frames: {len(shots)} ({fps} per second) in {out / 'frames'}",
        f"- Contact sheets: {', '.join(str(s) for s in sheets)}",
        f"- Language: {speech['language']}",
        "",
        "## Caption",
        "",
        (meta.get("description") or "(none)").strip(),
        "",
        "## Transcript",
        "",
    ]
    md += [f"- [{s['start']:.1f}–{s['end']:.1f} s] {s['text']}" for s in speech["segments"]] or ["(no speech)"]
    (out / "manifest.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(out / "manifest.md")


if __name__ == "__main__":
    main()
