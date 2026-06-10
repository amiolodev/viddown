# 📥 VidDown

A lightweight, dependency-minimal CLI video downloader for **Facebook** and **YouTube**, written in pure Python.

- **Facebook** — zero dependencies, extracts video URLs directly from page HTML
- **YouTube** — powered by `yt-dlp` with an interactive format/quality picker

---

## Features

- Interactive platform menu
- Facebook Reels, videos, and public posts
- YouTube videos, Shorts, and playlists
- Quality picker — choose resolution, format, audio-only
- Progress bar with speed and size display
- No API keys required

---

## Requirements

- Python 3.11+
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) for YouTube support

**Optional but recommended:**

| Tool | Purpose | Install |
|------|---------|---------|
| [Deno](https://deno.land) | Unlocks more YouTube formats | `winget install DenoLand.Deno` |
| [ffmpeg](https://ffmpeg.org) | Merges best video + audio (required for 1080p+) | `winget install Gyan.FFmpeg` |

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/viddown.git
cd viddown
pip install yt-dlp
```

---

## Usage

```bash
python dl.py
```

```
┌─────────────────────────────┐
│      Video Downloader       │
├─────────────────────────────┤
│  1. Facebook                │
│  2. YouTube                 │
│  0. Exit                    │
└─────────────────────────────┘

Platform: 2
YouTube URL: https://youtube.com/shorts/Lh_JeTZx7Rs
```

For YouTube, a format picker is shown before downloading:

```
  [0] Best quality (auto — recommended)

  [Progressive — video + audio combined]
  [1] 360p     video/mp4

  [Video only — no audio]
  [2] 1080p    video/mp4  30fps
  [3] 720p     video/mp4  30fps

  [Audio only]
  [4] mp4      128kbps

  Pick [0-4]:
```

---

## Output

Downloads are saved in the current working directory:

| Platform | Filename |
|----------|---------|
| Facebook | `fb_<slug>.mp4` |
| YouTube  | `yt_<title>.<ext>` |

---

## How It Works

### Facebook
Fetches the page HTML using a browser User-Agent and extracts the direct video URL from embedded JSON fields (`browser_native_hd_url`, `playable_url`, etc.). No external libraries needed.

### YouTube
Uses `yt-dlp` under the hood — it handles YouTube's bot detection, PO token generation, and format negotiation internally. The script wraps it with a clean interactive format picker.

---

## Limitations

| Issue | Fix |
|-------|-----|
| Facebook private videos | Add a `Cookie` header from a logged-in browser session |
| YouTube 360p only | Install Deno + ffmpeg |
| YouTube age-restricted videos | Use `yt-dlp --cookies-from-browser chrome` |

---

## License

MIT
