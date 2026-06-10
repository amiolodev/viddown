#!/usr/bin/env python3
"""
dl.py — Facebook & YouTube video downloader
Requires: pip install yt-dlp
Usage:    python dl.py
"""

import re
import sys
import json
import urllib.request
import html as html_module

# ─── UTILS ────────────────────────────────────────────────────────────────────

def fetch_html(url: str) -> str:
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Upgrade-Insecure-Requests": "1",
    }
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="replace")

def download_raw(video_url: str, out_path: str, referer: str = ""):
    print(f"\n[+] Downloading...")
    req = urllib.request.Request(video_url, headers={
        "User-Agent": "Mozilla/5.0",
        "Referer": referer,
    })
    with urllib.request.urlopen(req, timeout=60) as resp:
        total = int(resp.headers.get("Content-Length", 0))
        downloaded = 0
        with open(out_path, "wb") as f:
            while chunk := resp.read(65536):
                f.write(chunk)
                downloaded += len(chunk)
                if total:
                    pct = downloaded * 100 // total
                    bar = "█" * (pct // 5) + "░" * (20 - pct // 5)
                    print(f"\r    [{bar}] {pct}% — {downloaded // 1024} KB", end="", flush=True)
                else:
                    print(f"\r    {downloaded // 1024} KB downloaded...", end="", flush=True)
    print(f"\n[+] Saved → {out_path}")

def safe_filename(base: str, ext: str) -> str:
    base = re.sub(r"[^\w\-]", "_", base)[:40]
    return f"{base}.{ext}"

# ─── FACEBOOK ─────────────────────────────────────────────────────────────────

def extract_facebook_video(html: str) -> str | None:
    for key in ("browser_native_hd_url", "browser_native_sd_url",
                "playable_url_quality_hd", "playable_url", "hd_src", "sd_src"):
        m = re.search(rf'"{key}"\s*:\s*"(https:[^"]+)"', html)
        if m:
            return (m.group(1)
                    .replace("\\u0025", "%")
                    .replace("\\/", "/")
                    .replace("\\u0026", "&"))
    m = re.search(r'<meta property="og:video"[^>]+content="([^"]+)"', html)
    if m:
        return html_module.unescape(m.group(1))
    return None

def download_facebook(url: str):
    print(f"\n[*] Fetching Facebook page...")
    try:
        page_html = fetch_html(url)
    except Exception as e:
        print(f"[-] Failed to fetch page: {e}")
        return
    video_url = extract_facebook_video(page_html)
    if not video_url:
        print("[-] Could not extract video URL.")
        print("    Tip: Private videos require a logged-in Cookie header.")
        return
    slug = url.rstrip("/").split("/")[-1] or "fb_video"
    filename = safe_filename("fb_" + slug, "mp4")
    download_raw(video_url, filename, referer="https://www.facebook.com/")

# ─── YOUTUBE (yt-dlp) ─────────────────────────────────────────────────────────

def check_ytdlp() -> bool:
    try:
        import yt_dlp
        return True
    except ImportError:
        return False

def download_youtube(url: str):
    if not check_ytdlp():
        print("\n[-] yt-dlp is not installed.")
        print("    Run: pip install yt-dlp")
        return

    import yt_dlp

    # First: fetch available formats so user can pick
    print("\n[*] Fetching available formats...\n")
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:
        print(f"[-] Failed to fetch info: {e}")
        return

    title = info.get("title", "video")
    formats = info.get("formats", [])

    # Build a clean list: progressive first, then video-only, then audio-only
    progressive, video_only, audio_only = [], [], []
    for f in formats:
        vcodec = f.get("vcodec", "none")
        acodec = f.get("acodec", "none")
        if vcodec != "none" and acodec != "none":
            progressive.append(f)
        elif vcodec != "none":
            video_only.append(f)
        elif acodec != "none":
            audio_only.append(f)

    print(f"  Title: {title}\n")

    all_choices = []

    # Option 0: best quality auto (let yt-dlp decide)
    print("  [0] Best quality (auto — recommended)")
    all_choices.append(None)

    idx = 1
    print("\n  [Progressive — video + audio combined]")
    if progressive:
        for f in progressive:
            res   = f.get("resolution") or f.get("height", "?")
            ext   = f.get("ext", "?")
            fps   = f.get("fps") or ""
            fps_s = f"  {fps}fps" if fps else ""
            size  = f.get("filesize") or f.get("filesize_approx") or 0
            size_s = f"  ~{size//1024//1024}MB" if size else ""
            print(f"  [{idx}] {str(res):8s}  {ext}{fps_s}{size_s}")
            all_choices.append(f["format_id"])
            idx += 1
    else:
        print("  (none)")

    print("\n  [Video only — no audio]")
    if video_only:
        for f in video_only:
            res   = f.get("resolution") or f.get("height", "?")
            ext   = f.get("ext", "?")
            fps   = f.get("fps") or ""
            fps_s = f"  {fps}fps" if fps else ""
            print(f"  [{idx}] {str(res):8s}  {ext}{fps_s}  (no audio)")
            all_choices.append(f["format_id"])
            idx += 1
    else:
        print("  (none)")

    print("\n  [Audio only]")
    if audio_only:
        for f in audio_only:
            abr   = f.get("abr") or ""
            abr_s = f"  {abr}kbps" if abr else ""
            ext   = f.get("ext", "?")
            print(f"  [{idx}] {ext:8s}{abr_s}")
            all_choices.append(f["format_id"])
            idx += 1
    else:
        print("  (none)")

    print()
    try:
        choice = int(input(f"  Pick [0-{len(all_choices)-1}]: ").strip())
        if not (0 <= choice < len(all_choices)):
            raise ValueError
    except (ValueError, KeyboardInterrupt):
        print("[-] Invalid choice.")
        return

    fmt_id = all_choices[choice]
    safe_title = re.sub(r"[^\w\-]", "_", title)[:40]
    out_tmpl = f"yt_{safe_title}.%(ext)s"

    ydl_opts = {
        "outtmpl": out_tmpl,
        "quiet": False,
        "no_warnings": False,
    }
    if fmt_id is not None:
        ydl_opts["format"] = fmt_id

    print(f"\n[*] Downloading...\n")
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print(f"\n[+] Done → {out_tmpl.replace('%(ext)s', '*')}")
    except Exception as e:
        print(f"\n[-] Download failed: {e}")

# ─── MAIN MENU ────────────────────────────────────────────────────────────────

PLATFORMS = {
    "1": ("Facebook", download_facebook),
    "2": ("YouTube",  download_youtube),
}

def main():
    print("┌─────────────────────────────┐")
    print("│      Video Downloader       │")
    print("├─────────────────────────────┤")
    for k, (name, _) in PLATFORMS.items():
        print(f"│  {k}. {name:<25s}│")
    print("│  0. Exit                    │")
    print("└─────────────────────────────┘")

    choice = input("\nPlatform: ").strip()
    if choice == "0":
        sys.exit(0)
    if choice not in PLATFORMS:
        print("[-] Invalid choice.")
        sys.exit(1)

    platform_name, handler = PLATFORMS[choice]
    url = input(f"{platform_name} URL: ").strip()
    if not url:
        print("[-] No URL entered.")
        sys.exit(1)

    handler(url)

if __name__ == "__main__":
    main()
