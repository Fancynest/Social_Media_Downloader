# -*- coding: utf-8 -*-
"""
Twitter / X Batch Downloader (Foto & Video)
===========================================
Mengunduh foto resolusi asli dan video resolusi tertinggi dari daftar tautan
postingan X/Twitter menggunakan Fast Direct FxTwitter CDN Resolver,
gallery-dl, dan yt-dlp fallback.
"""

import os
import sys
import re
import time
import json
import shutil
import urllib.request
import subprocess
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

_ui_root = Path(__file__).resolve().parent.parent.parent / "Aplikasi_Downloader"
if str(_ui_root) not in sys.path:
    sys.path.insert(0, str(_ui_root))
from tema_warna_terminal import print_banner, print_kv_panel, print_summary_table, resolve_module_paths

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_DIR = Path(__file__).resolve().parent
_DATA_DIR, OUTPUT_DIR, TXT_FILE, _ISOLATED_APP = resolve_module_paths(BASE_DIR, "link_video.txt")
ARCHIVE_FILE = _DATA_DIR / "download_history.txt"
COOKIE_FILE = _DATA_DIR / "input_cookie.txt"
COOKIE_ACTIVE = _DATA_DIR / ".cookies_active.txt"


def find_ytdlp() -> str:
    bin_path = shutil.which("yt-dlp")
    if bin_path:
        return bin_path
    winget_path = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for match in winget_path.glob("**/yt-dlp.exe"):
        if match.is_file():
            return str(match)
    try:
        import yt_dlp
    except ImportError:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "yt-dlp>=2024.0.0"])
        except Exception:
            pass
    return "yt-dlp"


def sanitize_filename(name: str) -> str:
    name = re.sub(r'[\r\n\t]+', ' ', name)
    name = re.sub(r'[\\/*?:"<>|]', '_', name)
    name = re.sub(r'[\x00-\x1f\x7f]', '', name).strip(' ._')
    return name[:60] if name else "media"


def clean_url(raw_url: str) -> str:
    url = raw_url.strip()
    url = re.sub(r'https?://(?:www\.)?(?:vx|fx)?twitter\.com', 'https://x.com', url)
    url = re.sub(r'https?://(?:www\.)?fixupx\.com', 'https://x.com', url)
    if "status/" in url and "?" in url:
        url = url.split("?")[0]
    return url


def load_archive() -> set:
    if not ARCHIVE_FILE.exists():
        return set()
    try:
        with open(ARCHIVE_FILE, "r", encoding="utf-8", errors="ignore") as f:
            return set(line.strip() for line in f if line.strip())
    except Exception:
        return set()


def append_archive(identifier: str):
    try:
        with open(ARCHIVE_FILE, "a", encoding="utf-8") as f:
            f.write(f"{identifier}\n")
    except Exception:
        pass


def prepare_clean_cookie_file() -> Path | None:
    candidate_inputs = [COOKIE_FILE] + ([] if _ISOLATED_APP else [BASE_DIR.parent / "input_cookie.txt"])
    for c_file in candidate_inputs:
        if c_file.exists() and c_file.stat().st_size > 20:
            raw_text = c_file.read_text(encoding="utf-8-sig", errors="ignore").lstrip("\ufeff").strip()
            lines = [l for l in raw_text.splitlines() if l.strip() and not l.strip().startswith("#")]
            if lines:
                if any("\t" in l for l in lines) or any("# netscape" in l.lower() for l in raw_text.splitlines()):
                    idx = raw_text.find("# Netscape")
                    base_lines = (raw_text[idx:] if idx != -1 else raw_text).splitlines()
                    extra_lines = []
                    for l in base_lines:
                        if l.strip() and not l.strip().startswith("#") and "\t" in l:
                            parts = l.split("\t")
                            if parts[0].lstrip(".") == "x.com" and len(parts) >= 7:
                                extra_lines.append(".twitter.com\t" + "\t".join(parts[1:]))
                    clean_content = ("# Netscape HTTP Cookie File\n" + "\n".join(
                        [l for l in base_lines if not l.strip().lower().startswith("# netscape")] + extra_lines
                    )).strip() + "\n"
                else:
                    cookie_str = raw_text
                    if cookie_str.lower().startswith("cookie:"):
                        cookie_str = cookie_str[7:].strip()
                    tokens = [t.strip() for t in cookie_str.replace("\n", ";").split(";") if t.strip()]
                    entries = []
                    for token in tokens:
                        if "=" in token:
                            k, v = token.split("=", 1)
                            k, v = k.strip(), v.strip()
                            if k and not k.startswith("#"):
                                entries.append(f".x.com\tTRUE\t/\tTRUE\t2147483647\t{k}\t{v}")
                                entries.append(f".twitter.com\tTRUE\t/\tTRUE\t2147483647\t{k}\t{v}")
                    if entries:
                        clean_content = "# Netscape HTTP Cookie File\n" + "\n".join(entries) + "\n"
                    else:
                        clean_content = "# Netscape HTTP Cookie File\n" + raw_text + "\n"

                COOKIE_ACTIVE.write_text(clean_content, encoding="utf-8")
                return COOKIE_ACTIVE
    return None


def download_file(url: str, dest_path: Path) -> bool:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://x.com/",
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as response, open(dest_path, "wb") as out_file:
            total_size = int(response.headers.get("Content-Length", 0))
            downloaded = 0
            chunk_size = 1024 * 512
            while True:
                chunk = response.read(chunk_size)
                if not chunk:
                    break
                out_file.write(chunk)
                downloaded += len(chunk)
                mb_cur = downloaded / (1024 * 1024)
                if total_size > 0:
                    percent = (downloaded / total_size) * 100
                    mb_tot = total_size / (1024 * 1024)
                    print(f"\r     [*] Mengunduh: {percent:5.1f}% [{mb_cur:.1f} MB / {mb_tot:.1f} MB]", end="", flush=True)
                else:
                    print(f"\r     [*] Mengunduh: [{mb_cur:.1f} MB]", end="", flush=True)
            print()
        return True
    except Exception as e:
        print(f"\n     [!] Kendala unduh langsung: {e}")
        if dest_path.exists():
            try:
                dest_path.unlink()
            except Exception:
                pass
        return False


def try_fxtwitter_api(tweet_id: str) -> bool:
    api_url = f"https://api.fxtwitter.com/i/status/{tweet_id}"
    req = urllib.request.Request(
        api_url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json",
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode("utf-8"))
    except Exception:
        return False

    if data.get("code") != 200:
        return False

    tweet = data.get("tweet", {})
    if not tweet:
        return False

    author = tweet.get("author", {}).get("screen_name", "user")
    created_ts = tweet.get("created_timestamp")
    if created_ts:
        try:
            date_str = datetime.fromtimestamp(created_ts).strftime("%Y-%m-%d")
        except Exception:
            date_str = datetime.now().strftime("%Y-%m-%d")
    else:
        date_str = datetime.now().strftime("%Y-%m-%d")

    caption_clean = sanitize_filename(tweet.get("text", ""))
    base_prefix = f"[{date_str}] [{author}] {caption_clean} ({tweet_id})"

    media = tweet.get("media", {})
    media_list = media.get("all", [])
    if not media_list:
        media_list = media.get("videos", []) + media.get("photos", [])

    if not media_list:
        return False

    success_any = False
    for i, m in enumerate(media_list):
        m_type = m.get("type", "photo")
        suffix = f"_{i+1}" if len(media_list) > 1 else ""

        if m_type in ("video", "gif"):
            m_url = m.get("url", "")
            if m.get("variants"):
                mp4_variants = [v for v in m["variants"] if v.get("content_type") == "video/mp4"]
                if mp4_variants:
                    best = max(mp4_variants, key=lambda v: v.get("bitrate", 0))
                    m_url = best.get("url", m_url)

            if not m_url:
                continue

            filename = f"{base_prefix}{suffix}.mp4"
            dest = OUTPUT_DIR / filename
            if dest.exists() and dest.stat().st_size > 1000:
                print(f"     [✓] Video sudah ada: {filename}")
                success_any = True
                continue

            print(f"     [*] Mengunduh Video via CDN...")
            if download_file(m_url, dest):
                print(f"     [✓] Video tersimpan: {filename}")
                success_any = True
        else:
            m_url = m.get("url", "")
            if not m_url:
                continue

            orig_url_media = m_url.split("?")[0] + "?name=orig" if "twimg.com" in m_url else m_url
            ext = "jpg"
            if ".png" in m_url.lower():
                ext = "png"
            elif ".webp" in m_url.lower():
                ext = "webp"

            filename = f"{base_prefix}{suffix}.{ext}"
            dest = OUTPUT_DIR / filename
            if dest.exists() and dest.stat().st_size > 1000:
                print(f"     [✓] Foto sudah ada: {filename}")
                success_any = True
                continue

            print(f"     [*] Mengunduh Foto resolusi asli...")
            if download_file(orig_url_media, dest) or download_file(m_url, dest):
                print(f"     [✓] Foto tersimpan: {filename}")
                success_any = True

    return success_any


def try_vxtwitter_api(tweet_id: str, orig_url: str) -> bool:
    m = re.search(r'x\.com/([^/]+)/status/\d+', orig_url)
    author_guess = m.group(1) if m else "i"
    api_url = f"https://api.vxtwitter.com/{author_guess}/status/{tweet_id}"
    req = urllib.request.Request(
        api_url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode("utf-8"))
    except Exception:
        return False

    date_str = ""
    if "date" in data and data["date"]:
        try:
            dt = parsedate_to_datetime(data["date"])
            date_str = dt.strftime("%Y-%m-%d")
        except Exception:
            pass
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

    author = data.get("user_screen_name", author_guess)
    caption_clean = sanitize_filename(data.get("text", "tweet"))
    base_prefix = f"[{date_str}] [{author}] {caption_clean} ({tweet_id})"

    media_list = data.get("media_extended", [])
    if not media_list and "mediaURLs" in data:
        media_list = [{"url": u, "type": "image"} for u in data["mediaURLs"]]

    if not media_list:
        return False

    success_any = False
    for i, m in enumerate(media_list):
        m_type = m.get("type", "image")
        m_url = m.get("url", "")
        if not m_url:
            continue

        suffix = f"_{i+1}" if len(media_list) > 1 else ""

        if m_type in ("video", "gif"):
            filename = f"{base_prefix}{suffix}.mp4"
            dest = OUTPUT_DIR / filename
            if dest.exists() and dest.stat().st_size > 1000:
                print(f"     [✓] Video sudah ada: {filename}")
                success_any = True
                continue
            print(f"     [*] Mengunduh Video via CDN...")
            if download_file(m_url, dest):
                print(f"     [✓] Video tersimpan: {filename}")
                success_any = True
        else:
            orig_url_media = m_url.split("?")[0] + "?name=orig" if "twimg.com" in m_url else m_url
            ext = "jpg"
            if ".png" in m_url.lower():
                ext = "png"
            elif ".webp" in m_url.lower():
                ext = "webp"

            filename = f"{base_prefix}{suffix}.{ext}"
            dest = OUTPUT_DIR / filename
            if dest.exists() and dest.stat().st_size > 1000:
                print(f"     [✓] Foto sudah ada: {filename}")
                success_any = True
                continue
            print(f"     [*] Mengunduh Foto resolusi asli...")
            if download_file(orig_url_media, dest) or download_file(m_url, dest):
                print(f"     [✓] Foto tersimpan: {filename}")
                success_any = True

    return success_any


def try_download_twitter_api(url: str) -> bool:
    m = re.search(r'status/(\d+)', url)
    if not m:
        return False
    tweet_id = m.group(1)

    # 1. Coba FxTwitter API (Primary - sangat cepat & mendukung Video Amplify/Resolusi Penuh)
    if try_fxtwitter_api(tweet_id):
        return True

    # 2. Coba VxTwitter API (Fallback)
    if try_vxtwitter_api(tweet_id, url):
        return True

    return False


def download_with_gallery_dl(url: str, cookie_file: Path | None) -> bool:
    cmd = [
        sys.executable, "-m", "gallery_dl",
        "-d", str(OUTPUT_DIR),
        "--no-mtime",
        url
    ]
    if cookie_file:
        cmd.extend(["--cookies", str(cookie_file)])
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", timeout=120)
        if proc.returncode == 0:
            lines = [l.strip() for l in (proc.stdout or "").splitlines() if l.strip()]
            if lines:
                print(f"     [✓] Tersimpan via gallery-dl ({Path(lines[-1].lstrip('# ')).name})")
            return True
        err_lines = [l.strip() for l in (proc.stdout or "").splitlines() if "error" in l.lower() or "warning" in l.lower()]
        if err_lines:
            print(f"     [!] gallery-dl: {err_lines[-1]}")
        return False
    except Exception as e:
        print(f"     [!] gallery-dl error: {e}")
        return False


def download_with_ytdlp(url: str, ytdlp_bin: str, cookie_file: Path | None) -> bool:
    outtmpl = str(OUTPUT_DIR / "[%(upload_date)s] [%(uploader)s] %(title).60s (%(id)s).%(ext)s")
    cmd = [
        ytdlp_bin,
        "--no-playlist",
        "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "--merge-output-format", "mp4",
        "-o", outtmpl,
        "--no-warnings",
        url,
    ]
    if cookie_file:
        cmd.extend(["--cookies", str(cookie_file)])

    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    if res.returncode == 0:
        print("     [✓] Berhasil diunduh via yt-dlp!")
        return True
    err_lines = [l.strip() for l in (res.stdout or "").splitlines() if "error" in l.lower()]
    if err_lines:
        print(f"     [!] yt-dlp: {err_lines[-1]}")
    return False


def load_links():
    if not TXT_FILE.exists():
        with open(TXT_FILE, "w", encoding="utf-8") as f:
            f.write("# Tempelkan tautan postingan X / Twitter di sini (1 per baris):\n")
        return []

    links = []
    with open(TXT_FILE, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip().lstrip("\ufeff").strip()
            if not line or line.startswith("#") or not re.match(r'^https?://', line, re.I):
                continue
            links.append(clean_url(line))
    return links


def main():
    print_banner("TWITTER / X BATCH DOWNLOADER", "Foto Resolusi Asli & Video Terbaik • gallery-dl + yt-dlp", accent="bright_blue")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ytdlp_bin = find_ytdlp()
    cookie_file = prepare_clean_cookie_file()
    archive = load_archive()

    links = load_links()
    if not links:
        print(f"\n[!] Berkas '{TXT_FILE.name}' masih kosong.")
        print(f"    Silakan buka '{TXT_FILE.name}' atau klik 'BUKA_NOTEPAD_LINK.bat'")
        print("    lalu tempelkan tautan postingan yang ingin diunduh.")
        return

    print_kv_panel("STATUS ANTREAN", [
        ("Cookies", f"Aktif ({cookie_file.name})" if cookie_file else "Publik Anonim"),
        ("Total Tautan", f"{len(links)} postingan"),
        ("Folder Output", str(OUTPUT_DIR)),
    ], border_style="bright_blue")

    success_count = 0
    total = len(links)

    for idx, url in enumerate(links, start=1):
        print(f"\n[{idx}/{total}] Memproses: {url}")
        m = re.search(r'status/(\d+)', url)
        tweet_id = m.group(1) if m else url

        if tweet_id in archive:
            print("     [-] Sudah pernah diunduh sebelumnya, dilewati.")
            success_count += 1
            continue

        ok = False
        if cookie_file:
            print("     [*] Mengunduh via gallery-dl (dengan cookies)...")
            ok = download_with_gallery_dl(url, cookie_file)
            if not ok:
                print("     [*] Mencoba yt-dlp (dengan cookies)...")
                ok = download_with_ytdlp(url, ytdlp_bin, cookie_file)
            if not ok:
                print("     [*] Mencoba Direct API resolver...")
                ok = try_download_twitter_api(url)
        else:
            ok = try_download_twitter_api(url)
            if not ok:
                print("     [*] Direct resolver gagal/butuh login. Mencoba gallery-dl...")
                ok = download_with_gallery_dl(url, cookie_file)
            if not ok:
                print("     [*] Mencoba yt-dlp...")
                ok = download_with_ytdlp(url, ytdlp_bin, cookie_file)

        if ok:
            append_archive(tweet_id)
            archive.add(tweet_id)
            success_count += 1
        else:
            print(f"     [x] Gagal mengunduh postingan: {url}")

    print_summary_table(
        "RINGKASAN UNDUHAN X / TWITTER",
        ["Total Antrean", "Berhasil", "Gagal", "Folder"],
        [[total, success_count, total - success_count, OUTPUT_DIR.name]],
        footer=f"Selesai! Seluruh berkas tersimpan di: {OUTPUT_DIR}",
        border_style="green",
    )


if __name__ == "__main__":
    main()
