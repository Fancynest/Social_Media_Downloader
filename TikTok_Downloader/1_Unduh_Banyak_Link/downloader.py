# -*- coding: utf-8 -*-
"""
TikTok Batch Downloader (Video No-Watermark & Slide Foto)
=========================================================
Mengunduh video TikTok tanpa watermark dan slide foto dari daftar link Notepad
dengan kualitas terbaik serta dukungan bypass cookies untuk video privat/18+.
"""

import os
import sys
import re
import shutil
import subprocess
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
_DATA_DIR, OUTPUT_DIR, TXT_FILE, _ISOLATED_APP = resolve_module_paths(BASE_DIR, "link_tiktok.txt")
ARCHIVE_FILE = _DATA_DIR / "download_history.txt"
COOKIE_INPUT = _DATA_DIR / "input_cookie.txt"
COOKIE_ACTIVE = _DATA_DIR / ".cookies_active.txt"
COOKIE_DIRECT = _DATA_DIR / "cookies.txt"


def prepare_clean_cookie_file() -> Path | None:
    # 1. Cek apakah ada input_cookie.txt di folder saat ini atau parent
    candidate_inputs = [COOKIE_INPUT] + ([] if _ISOLATED_APP else [BASE_DIR.parent / "input_cookie.txt"])
    for c_in in candidate_inputs:
        if c_in.exists() and c_in.stat().st_size > 20:
            raw_text = c_in.read_text(encoding="utf-8-sig", errors="ignore").lstrip("\ufeff").strip()
            lines = [l for l in raw_text.splitlines() if l.strip() and not l.strip().startswith("#")]
            if lines:
                if any("\t" in l for l in lines) or any("# netscape" in l.lower() for l in raw_text.splitlines()):
                    idx = raw_text.find("# Netscape")
                    clean_content = (raw_text[idx:] if idx != -1 else "# Netscape HTTP Cookie File\n" + raw_text).strip() + "\n"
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
                                entries.append(f".tiktok.com\tTRUE\t/\tTRUE\t2147483647\t{k}\t{v}")
                    if entries:
                        clean_content = "# Netscape HTTP Cookie File\n" + "\n".join(entries) + "\n"
                    else:
                        clean_content = "# Netscape HTTP Cookie File\n" + raw_text + "\n"

                COOKIE_ACTIVE.write_text(clean_content, encoding="utf-8")
                return COOKIE_ACTIVE

    # 2. Cek apakah ada cookies.txt langsung
    direct_candidates = [COOKIE_DIRECT] + ([] if _ISOLATED_APP else [BASE_DIR.parent / "cookies.txt"])
    for c_dir in direct_candidates:
        if c_dir.exists() and c_dir.stat().st_size > 20:
            return c_dir

    return None


def clean_url(raw_url: str) -> str:
    url = raw_url.strip()
    if "tiktok.com" in url and ("/@" in url and ("/video/" in url or "/photo/" in url)):
        if "?" in url:
            url = url.split("?")[0]
    return url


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
        return proc.returncode == 0
    except Exception:
        return False


def load_links():
    if not TXT_FILE.exists():
        with open(TXT_FILE, "w", encoding="utf-8") as f:
            f.write("# Tempelkan tautan video TikTok di sini (1 per baris):\n")
        return []

    links = []
    with open(TXT_FILE, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip().lstrip("\ufeff").strip()
            if not line or line.startswith("#"):
                continue
            links.append(clean_url(line))
    return links


def main():
    print_banner("TIKTOK BATCH DOWNLOADER", "Video No-Watermark & Slide Foto • yt-dlp + gallery-dl", accent="bright_cyan")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    links = load_links()

    if not links:
        print(f"\n[!] Berkas '{TXT_FILE.name}' masih kosong.")
        print(f"    Silakan buka '{TXT_FILE.name}' atau klik 'BUKA_NOTEPAD_LINK.bat'")
        print("    lalu tempelkan tautan video/foto TikTok yang ingin diunduh.")
        return

    cookie_file = prepare_clean_cookie_file()
    print_kv_panel("STATUS ANTREAN TIKTOK", [
        ("Total Tautan", f"{len(links)} link"),
        ("Cookies", cookie_file.name if cookie_file else "Mode Anonim"),
    ], border_style="bright_cyan")

    try:
        import yt_dlp
    except ImportError:
        import subprocess
        print("\n[*] Library 'yt-dlp' belum terpasang. Memasang otomatis...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "yt-dlp>=2024.0.0"])
            import yt_dlp
            print("[✓] Library 'yt-dlp' berhasil dipasang!\n")
        except Exception as e:
            print(f"[x] Gagal memasang otomatis: {e}")
            print("    Silakan jalankan: pip install -r requirements.txt")
            return

    has_ffmpeg = shutil.which("ffmpeg") is not None
    outtmpl = str(OUTPUT_DIR / "%(uploader,creator|TikTok)s - %(upload_date|NA)s - %(title).80s [%(id)s].%(ext)s")

    ydl_opts = {
        "format": "best",
        "outtmpl": outtmpl,
        "merge_output_format": "mp4" if has_ffmpeg else None,
        "download_archive": str(ARCHIVE_FILE),
        "ignoreerrors": True,
        "no_warnings": False,
        "quiet": False,
        "noplaylist": False,
    }

    if cookie_file:
        ydl_opts["cookiefile"] = str(cookie_file)

    print("\n[*] Memulai proses pengunduhan...")
    print("-" * 65)

    total = len(links)
    success = 0

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for idx, url in enumerate(links, start=1):
            print(f"\n[{idx}/{total}] Memproses: {url}")
            downloaded = False
            try:
                ret = ydl.download([url])
                if ret == 0:
                    downloaded = True
            except Exception as e:
                print(f"     [!] yt-dlp kendala ({e})")

            if not downloaded:
                print("     [*] Mencoba unduh via gallery-dl...")
                if download_with_gallery_dl(url, cookie_file):
                    print("     [✓] Berhasil diunduh via gallery-dl!")
                    downloaded = True

            if downloaded:
                success += 1
            else:
                print(f"     [x] Gagal mengunduh: {url}")

    print_summary_table(
        "RINGKASAN UNDUHAN TIKTOK",
        ["Total", "Berhasil", "Folder"],
        [[total, success, OUTPUT_DIR.name]],
        footer=f"Berkas tersimpan di folder: {OUTPUT_DIR}",
        border_style="green",
    )


if __name__ == "__main__":
    main()
