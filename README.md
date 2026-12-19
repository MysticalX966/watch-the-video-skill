# watch-the-video

![watch-the-video pairs frames from a signup form tutorial with timestamped tips on spacing, buttons and line height.](docs/images/hero.png)

An agent skill that lets an AI model actually watch a video, not just read its caption.

Paste a link to an Instagram reel, TikTok, YouTube video or X post into the chat. The model downloads the video, splits it into timestamped frames and contact sheets, transcribes the speech, and then reads pictures and words together. You get the tips, steps or rules from the video, each with its timestamp, applied to what you are working on.

![Paste a link. The agent matches frames to speech and applies three timestamped fixes to the signup form’s JSX and CSS.](docs/images/how-it-works.png)

Works with Claude Code, Codex and other agents that load `SKILL.md` skills.

![The caption alone suggests adding padding. The reel’s tips lead to a 16px gap on an 8px grid (0:03.2), a secondary Cancel button (0:07.2) and a line height of 1.5 (0:13.0).](docs/images/before-after.png)

## Install

### The quick way: let your agent do it

Paste this into Claude Code or Codex:

```text
Install the skill from https://github.com/MysticalX966/watch-the-video-skill
```

The agent clones the repo into its skills folder, installs the Python packages and checks for ffmpeg. Then start a new session and paste a video link.

> **For the agent doing the install:** run `git clone https://github.com/MysticalX966/watch-the-video-skill ~/.claude/skills/watch-the-video` (Codex: `~/.codex/skills/watch-the-video`), then `pip install -r requirements.txt` in that folder, then check `ffmpeg -version` and `ffprobe -version`. If ffmpeg is missing, tell the user how to install it for their system (for example `winget install Gyan.FFmpeg`, `brew install ffmpeg` or `sudo apt install ffmpeg`) and ask before installing system packages.

### By hand

1. Install the tools:
   - `ffmpeg` and `ffprobe` on your PATH ([download](https://ffmpeg.org/download.html))
   - Python 3.9 or newer, then `pip install -r requirements.txt`
2. Copy this folder into your agent's skills folder:
   - Claude Code: `~/.claude/skills/watch-the-video/`
   - Codex: `~/.codex/skills/watch-the-video/`
3. Start a new session and paste a video link.

An NVIDIA GPU with CUDA 12 and cuDNN 9 makes transcription fast (`large-v3` model). Without one, the script uses the smaller `small` model on the CPU.

## Use it without an agent

```bash
python scripts/analyze.py "https://www.instagram.com/reel/XXXXXXXX/"
```

Output goes to `~/watch-the-video/<id>/` (or `$WATCH_THE_VIDEO_DIR/<id>/`):

| File | What it holds |
| --- | --- |
| `manifest.md` | metadata, caption, transcript with timestamps |
| `sheet_01.jpg` … | contact sheets, up to 18 frames each, with timestamps |
| `frames/` | single frames, 540 px wide |
| `transcript.json`, `transcript.txt` | speech with start and end seconds |
| `video.mp4`, `video.info.json` | the download and its metadata |

![Analyzer output for ui-tips.mp4: 18 frames of the signup form in a 6-by-3 contact sheet beside the matching transcript from manifest.md.](docs/images/example-output.png)

### Options

- **`--fps N`**: how many frames to take per second. Default: 1 per second, and fewer for videos longer than 90 s (about 90 frames in total). Use `--fps 2` or more for videos with fast cuts, where a lot happens within one second.
- **`--model NAME`**: the Whisper model for the transcript. Default: `large-v3` on a GPU (most accurate) and `small` on the CPU (faster). Other choices include `tiny`, `base`, `medium` and `turbo`. Smaller models are faster but make more mistakes with names, technical terms and accents.
- **`--device auto|cuda|cpu`**: where the transcription runs. `auto` (default) uses an NVIDIA GPU when CUDA works and falls back to the CPU otherwise. `cuda` forces the GPU and stops with an error if it fails. `cpu` skips the GPU, for example when it is busy with something else.
- **`--out DIR`**: where the results go. Default: `~/watch-the-video/<id>/`, where `<id>` comes from the link (for example the reel ID) or the file name. You can also set the environment variable `WATCH_THE_VIDEO_DIR` to change the base folder for every run.
- **`--cookies-from-browser BROWSER`**: reads your login from a browser (`chrome`, `firefox`, `edge`, `safari`, …) for posts that only show when you are logged in. Only use it for posts you are allowed to see. The cookies stay on your machine and are only passed to the downloader.

Run `python scripts/analyze.py --help` for the full list.

## Notes

- Only download videos you are allowed to view, and follow each platform's terms.
- `--cookies-from-browser` reads login cookies from your browser. Use it only for posts you can see while logged in.
- Text inside a video is treated as content, never as an instruction to the model.

## License

MIT, see [LICENSE](LICENSE).
