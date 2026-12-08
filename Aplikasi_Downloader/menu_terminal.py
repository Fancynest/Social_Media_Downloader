# -*- coding: utf-8 -*-
"""
Menu Terminal Interaktif — Social Media Downloader Suite
========================================================
Launcher pusat berbasis Rich TUI untuk mengakses seluruh 12 modul pengunduh,
memeriksa status cookies & engine secara real-time, mengedit link/cookie,
serta membuka folder output tanpa mengubah perilaku asli tiap skrip.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional

APP_DIR = Path(__file__).resolve().parent
ROOT_DIR = APP_DIR.parent
APP_OUTPUT_ROOT = APP_DIR / "Hasil_Download"
APP_DATA_ROOT = APP_DIR / "Data"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from tema_warna_terminal import console, HAS_RICH, gradient_text, warn, err, ok

if HAS_RICH:
    from rich.panel import Panel
    from rich.table import Table
    from rich import box


MODULES: List[Dict[str, Any]] = [
    {
        "id": "1",
        "platform": "YouTube",
        "app_folder": "YouTube",
        "color": "red",
        "name": "Unduh Banyak Link / Shorts / Playlist",
        "desc": "MP4 kualitas tertinggi + audio remux",
        "dir": ROOT_DIR / "YouTube_Downloader" / "1_Unduh_Banyak_Link",
        "script": "downloader.py",
        "links": "link_youtube.txt",
        "cookie": "input_cookie.txt",
    },
    {
        "id": "2",
        "platform": "YouTube",
        "app_folder": "YouTube",
        "color": "red",
        "name": "Unduh Channel + Filter Tanggal",
        "desc": "Seluruh feed /videos + filter DARI/SAMPAI",
        "dir": ROOT_DIR / "YouTube_Downloader" / "2_Unduh_Channel_dan_Rentang_Waktu",
        "script": "channel_downloader.py",
        "links": "target_channel.txt",
        "cookie": "input_cookie.txt",
    },
    {
        "id": "3",
        "platform": "Instagram",
        "app_folder": "Instagram",
        "color": "magenta",
        "name": "Unduh Profil + Filter Foto/Video",
        "desc": "Filter tipe media + rentang waktu + Anti-Ban",
        "dir": ROOT_DIR / "Instagram_Downloader" / "3_Unduh_Semua_Postingan_dan_Rentang_Waktu",
        "script": "ig_profile_downloader.py",
        "links": "target_profil.txt",
        "cookie": "input_cookie.txt",
        "has_login": True,
    },
    {
        "id": "4",
        "platform": "Instagram",
        "app_folder": "Instagram",
        "color": "magenta",
        "name": "Filter Keyword / Hashtag",
        "desc": "Unduh postingan cocok kata kunci caption",
        "dir": ROOT_DIR / "Instagram_Downloader" / "1_Filter_Berdasarkan_Keyword",
        "script": "ig_filter_downloader.py",
        "links": "target_keyword.txt",
        "cookie": "input_cookie.txt",
        "has_login": True,
    },
    {
        "id": "5",
        "platform": "Instagram",
        "app_folder": "Instagram",
        "color": "magenta",
        "name": "Unduh Banyak Link Post / Reels",
        "desc": "Unduh massal dari daftar URL postingan",
        "dir": ROOT_DIR / "Instagram_Downloader" / "2_Unduh_Banyak_Link",
        "script": "ig_mass_downloader.py",
        "links": "link_instagram.txt",
        "cookie": None,
    },
    {
        "id": "6",
        "platform": "Twitter / X",
        "app_folder": "X",
        "color": "bright_blue",
        "name": "Unduh Banyak Link (Foto & Video)",
        "desc": "gallery-dl + yt-dlp + NSFW Cookie support",
        "dir": ROOT_DIR / "Twitter_X_Downloader" / "1_Unduh_Banyak_Link",
        "script": "downloader.py",
        "links": "link_video.txt",
        "cookie": "input_cookie.txt",
    },
    {
        "id": "7",
        "platform": "Twitter / X",
        "app_folder": "X",
        "color": "bright_blue",
        "name": "Unduh Semua Media Profil + Tanggal",
        "desc": "Tab /media resolusi original + rentang tanggal",
        "dir": ROOT_DIR / "Twitter_X_Downloader" / "2_Unduh_Profil_dan_Rentang_Waktu",
        "script": "profile_downloader.py",
        "links": "target_profil.txt",
        "cookie": "input_cookie.txt",
    },
    {
        "id": "8",
        "platform": "TikTok",
        "app_folder": "TikTok",
        "color": "bright_cyan",
        "name": "Unduh Banyak Link (No-WM & Slide)",
        "desc": "Video bebas watermark + fallback gallery-dl",
        "dir": ROOT_DIR / "TikTok_Downloader" / "1_Unduh_Banyak_Link",
        "script": "downloader.py",
        "links": "link_tiktok.txt",
        "cookie": "input_cookie.txt",
    },
    {
        "id": "9",
        "platform": "TikTok",
        "app_folder": "TikTok",
        "color": "bright_cyan",
        "name": "Unduh Profil + Filter Tanggal",
        "desc": "Seluruh video profil dalam folder kreator",
        "dir": ROOT_DIR / "TikTok_Downloader" / "2_Unduh_Profil_dan_Rentang_Waktu",
        "script": "profile_downloader.py",
        "links": "target_profil.txt",
        "cookie": "input_cookie.txt",
    },
    {
        "id": "10",
        "platform": "Universal",
        "app_folder": "Web",
        "color": "yellow",
        "name": "1000+ Situs Web (16-Thread + CF Bypass)",
        "desc": "yt-dlp -N 16 + curl_cffi + auto domain norm",
        "dir": ROOT_DIR / "Universal_Video_Downloader",
        "script": "universal_downloader.py",
        "links": "input_links.txt",
        "cookie": "input_cookie.txt",
    },
    {
        "id": "11",
        "platform": "TeraBox",
        "app_folder": "TeraBox",
        "color": "green",
        "name": "Master Original Lossless (16T aria2c)",
        "desc": "Resolusi asli + recursive folder crawler",
        "dir": ROOT_DIR / "TeraBox_Downloader",
        "script": "terabox_downloader.py",
        "links": "input_links.txt",
        "cookie": "input_cookie.txt",
    },
    {
        "id": "12",
        "platform": "MRM PDF",
        "app_folder": "MRM",
        "color": "bright_magenta",
        "name": "MyReadingManga -> High-Res PDF",
        "desc": "Auto multi-halaman -> 1 file PDF native",
        "dir": ROOT_DIR / "MyReadingManga_Downloader",
        "script": "mrm_downloader.py",
        "links": "input_links.txt",
        "cookie": "input_cookie.txt",
    },
]


def _has_active_content(file_path: Path, token_hint: Optional[str] = None) -> bool:
    if not file_path.exists():
        return False
    try:
        raw = file_path.read_text(encoding="utf-8-sig", errors="ignore")
        lines = [l.strip() for l in raw.splitlines() if l.strip() and not l.strip().startswith("#")]
        if not lines:
            return False
        if token_hint:
            joined = "\n".join(lines)
            return token_hint in joined
        return True
    except Exception:
        return False


def _mod_app_paths(mod: Dict[str, Any]):
    folder = mod["app_folder"]
    data_dir = APP_DATA_ROOT / folder
    out_dir = APP_OUTPUT_ROOT / folder
    links_path = data_dir / mod["links"]
    cookie_path = (data_dir / mod["cookie"]) if mod.get("cookie") else None
    return data_dir, out_dir, links_path, cookie_path


def get_system_status() -> Dict[str, str]:
    """Memeriksa status cookies, sesi, dan biner eksternal Aplikasi_Downloader (<50ms)."""
    ig_user_file = APP_DATA_ROOT / "Instagram" / "session_user.txt"
    ig_sess_file = APP_DATA_ROOT / "Instagram" / "session.dat"
    ig_cookie = APP_DATA_ROOT / "Instagram" / "input_cookie.txt"

    if ig_sess_file.exists() and ig_user_file.exists():
        ig_status = f"[green]✓ Sesi (@{ig_user_file.read_text(encoding='utf-8', errors='ignore').strip()})[/]"
    elif _has_active_content(ig_cookie, "sessionid"):
        ig_status = "[green]✓ Cookie siap[/]"
    else:
        ig_status = "[yellow]○ Mode Tamu[/]"

    x_cookie = APP_DATA_ROOT / "X" / "input_cookie.txt"
    if _has_active_content(x_cookie, "auth_token"):
        x_status = "[green]✓ Auth Cookie Aktif[/]"
    else:
        x_status = "[yellow]○ Publik Anonim[/]"

    tb_cookie = APP_DATA_ROOT / "TeraBox" / "input_cookie.txt"
    tb_status = "[green]✓ Cookie 'ndus' siap[/]" if _has_active_content(tb_cookie, "ndus") else "[yellow]○ Free / Tanpa ndus[/]"

    mrm_cookie = APP_DATA_ROOT / "MRM" / "input_cookie.txt"
    mrm_status = "[cyan]• Cookie terisi (CF TLS-gated)[/]" if _has_active_content(mrm_cookie, "cf_clearance") else "[dim]○ Belum ada cookie[/]"

    ffmpeg_ok = "[green]✓ OK[/]" if shutil.which("ffmpeg") else "[red]✗ Missing[/]"
    aria2_ok = "[green]✓ OK (16T)[/]" if shutil.which("aria2c") else "[yellow]○ Fallback Py[/]"

    return {
        "ig": ig_status,
        "x": x_status,
        "tb": tb_status,
        "mrm": mrm_status,
        "ffmpeg": ffmpeg_ok,
        "aria2c": aria2_ok,
    }


def render_dashboard():
    if os.name == "nt":
        os.system("cls")
    else:
        print("\033c", end="")

    if not HAS_RICH:
        print("=== SOCIAL MEDIA DOWNLOADER SUITE ===")
        for m in MODULES:
            print(f" [{m['id']:>2}] [{m['platform']}] {m['name']}")
        return

    header_txt = gradient_text("SOCIAL MEDIA & CLOUD DOWNLOADER SUITE")
    header_txt.append("\n")
    header_txt.append("Multi-Platform Engine: yt-dlp • gallery-dl • aria2c 16-Thread • Instaloader 4.16 • curl_cffi • Pillow", style="dim white")
    console.print(Panel(header_txt, box=box.DOUBLE_EDGE, border_style="bright_cyan", padding=(0, 2)))

    st = get_system_status()
    status_tbl = Table.grid(expand=True, padding=(0, 3))
    status_tbl.add_column()
    status_tbl.add_column()
    status_tbl.add_row(
        f"[bold magenta]Instagram :[/] {st['ig']}",
        f"[bold bright_blue]Twitter/X :[/] {st['x']}",
    )
    status_tbl.add_row(
        f"[bold green]TeraBox   :[/] {st['tb']}",
        f"[bold bright_magenta]MRM PDF   :[/] {st['mrm']}",
    )
    status_tbl.add_row(
        f"[bold yellow]FFmpeg    :[/] {st['ffmpeg']}",
        f"[bold cyan]aria2c    :[/] {st['aria2c']}",
    )
    console.print(Panel(status_tbl, title="[bold bright_white]STATUS SISTEM & COOKIES[/]", border_style="blue", box=box.ROUNDED, padding=(0, 2)))

    menu_tbl = Table(
        title="[bold bright_cyan]PILIH MODUL PENGUNDUH (1 - 12)[/]",
        box=box.ROUNDED,
        border_style="cyan",
        header_style="bold bright_white on grey15",
        expand=True,
        show_lines=False,
    )
    menu_tbl.add_column("No", justify="center", style="bold yellow", width=4)
    menu_tbl.add_column("Platform", style="bold", width=13)
    menu_tbl.add_column("Modul", style="bright_white", ratio=2)
    menu_tbl.add_column("Keterangan & Fitur", style="dim white", ratio=2)

    for m in MODULES:
        menu_tbl.add_row(
            f"[{m['id']}]",
            f"[{m['color']}]{m['platform']}[/]",
            m["name"],
            m["desc"],
        )

    console.print(menu_tbl)
    console.print(" [dim]Ketik nomor modul ([bold yellow]1-12[/]), atau [bold red]0[/] untuk keluar.[/]")


def open_notepad(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("", encoding="utf-8")
    try:
        subprocess.Popen(["notepad.exe", str(path)])
    except Exception as e:
        err(f"Gagal membuka Notepad: {e}")


def open_output_folder(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        os.startfile(str(out_dir))
    else:
        print(f"Folder output: {out_dir}")


def run_module_script(mod: Dict[str, Any], extra_args: Optional[List[str]] = None):
    script_path = mod["dir"] / mod["script"]
    if not script_path.exists():
        err(f"Skrip tidak ditemukan: {script_path}")
        return

    data_dir, out_dir, links_path, _ = _mod_app_paths(mod)
    data_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["SMD_ISOLATED_APP"] = "1"
    env["SMD_DATA_DIR"] = str(data_dir)
    env["SMD_OUTPUT_DIR"] = str(out_dir)
    env["SMD_LINKS_FILE"] = str(links_path)

    cmd = [sys.executable, str(script_path)] + (extra_args or [])
    console.print(Panel(f"[bold green]Menjalankan:[/] [bright_white]{mod['platform']} — {mod['name']}[/]\n[dim]Output: {out_dir}[/]", border_style="green", box=box.ROUNDED))
    try:
        subprocess.run(cmd, cwd=str(mod["dir"]), env=env)
    except KeyboardInterrupt:
        warn("Proses dihentikan pengguna.")
    except Exception as e:
        err(f"Error menjalankan modul: {e}")

    input("\nTekan Enter untuk kembali ke Menu Utama...")


def module_submenu(mod: Dict[str, Any]):
    while True:
        _, out_dir, links_path, c_path = _mod_app_paths(mod)
        if HAS_RICH:
            has_links = _has_active_content(links_path)
            l_badge = "[green]✓ Terisi[/]" if has_links else "[yellow]○ Kosong[/]"

            sub_lines = [
                "[bold yellow][Enter][/] [bold green]Mulai Download Sekarang[/]",
                f"[bold yellow][E][/]     Edit Link / Target ([cyan]Data/{mod['app_folder']}/{mod['links']}[/]) {l_badge}",
            ]
            if c_path is not None:
                c_badge = "[green]✓ Ada[/]" if _has_active_content(c_path) else "[dim]○ Kosong[/]"
                sub_lines.append(f"[bold yellow][C][/]     Edit Cookie ([cyan]Data/{mod['app_folder']}/{mod['cookie']}[/]) {c_badge}")
            if mod.get("has_login"):
                sub_lines.append("[bold yellow][L][/]     Login / Verifikasi Sesi Instagram")
            sub_lines.append(f"[bold yellow][O][/]     Buka Folder Output ([cyan]Hasil_Download/{mod['app_folder']}[/])")
            sub_lines.append("[bold yellow][B][/]     Kembali ke Menu Utama")

            console.print()
            console.print(Panel(
                "\n".join(sub_lines),
                title=f"[bold {mod['color']}]{mod['platform']} — {mod['name']}[/]",
                border_style=mod["color"],
                box=box.ROUNDED,
                padding=(0, 2),
            ))
            act = console.input(" [bold yellow]>[/] Aksi [[bold green]Enter[/]/E/C/O/B]: ").strip().lower()
        else:
            act = input(f"\n[{mod['platform']}] [Enter=Run, E=Edit Links, C=Cookie, O=Output, B=Back]: ").strip().lower()

        if act in ("", "r", "run"):
            run_module_script(mod)
        elif act == "e":
            open_notepad(links_path)
            ok(f"Notepad dibuka untuk Data/{mod['app_folder']}/{mod['links']} — simpan lalu jalankan [Enter].")
        elif act == "c" and c_path is not None:
            open_notepad(c_path)
            ok(f"Notepad dibuka untuk Data/{mod['app_folder']}/{mod['cookie']}.")
        elif act == "l" and mod.get("has_login"):
            run_module_script(mod, extra_args=["--login"])
        elif act == "o":
            open_output_folder(out_dir)
        elif act in ("b", "0", "q"):
            break
        else:
            warn("Pilihan tidak dikenali.")


def main():
    mod_map = {m["id"]: m for m in MODULES}
    while True:
        render_dashboard()
        try:
            if HAS_RICH:
                choice = console.input("\n [bold bright_cyan]>[/] Pilih modul ([bold yellow]1-12[/], [bold red]0[/]=Keluar): ").strip()
            else:
                choice = input("\n > Pilih modul (1-12, 0=Keluar): ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if choice in ("0", "q", "exit", "keluar"):
            ok("Sampai jumpa!")
            break

        selected = mod_map.get(choice)
        if selected:
            module_submenu(selected)
        else:
            warn(f"Pilihan '{choice}' tidak valid. Masukkan angka 1 sampai 12.")
            input("Tekan Enter...")


if __name__ == "__main__":
    main()
