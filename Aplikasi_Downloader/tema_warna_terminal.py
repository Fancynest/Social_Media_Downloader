# -*- coding: utf-8 -*-
"""
Tema Warna & Panel Terminal Bersama untuk Social Media Downloader Suite
========================================================================
Menyediakan tampilan terminal berwarna (Panels, Tables, Status Badges, Gradient Header)
secara terpusat agar seluruh modul terlihat seragam, bersih, dan mudah dibaca.
"""

import os
import sys
from typing import Sequence, Tuple, Optional

if sys.platform == "win32":
    os.system("")  # Aktifkan ANSI VT100 escape sequences pada CMD/PowerShell lama
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich import box
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

console = Console(highlight=False) if HAS_RICH else None


def gradient_text(text: str, colors: Sequence[str] = ("bright_cyan", "cyan", "dodger_blue1", "medium_purple1", "magenta")) -> "Text":
    """Membuat teks dengan gradasi warna horizontal untuk header."""
    t = Text()
    if not text:
        return t
    n = len(text)
    c_len = len(colors)
    for i, ch in enumerate(text):
        idx = min(int(i * c_len / max(n, 1)), c_len - 1)
        t.append(ch, style=f"bold {colors[idx]}")
    return t


def print_banner(title: str, subtitle: str = "", accent: str = "bright_cyan"):
    """Menampilkan header panel berwarna untuk setiap modul."""
    if not HAS_RICH:
        print("=" * 65)
        print(f"  {title}")
        if subtitle:
            print(f"  {subtitle}")
        print("=" * 65)
        return

    body = gradient_text(title)
    if subtitle:
        body.append("\n")
        body.append(subtitle, style="dim white")

    panel = Panel(
        body,
        box=box.ROUNDED,
        border_style=accent,
        padding=(0, 2),
        expand=True,
    )
    console.print(panel)


def print_kv_panel(title: str, rows: Sequence[Tuple[str, str]], border_style: str = "blue"):
    """Menampilkan pasangan Key-Value terstruktur dalam Panel berwarna."""
    if not HAS_RICH:
        print(f"[{title}]")
        for k, v in rows:
            print(f"  {k:<16}: {v}")
        return

    tbl = Table.grid(padding=(0, 2))
    tbl.add_column(style="bold bright_white", no_wrap=True)
    tbl.add_column(style="dim", no_wrap=True)
    tbl.add_column(style="bright_cyan")
    for k, v in rows:
        tbl.add_row(k, ":", v)

    console.print(Panel(tbl, title=f"[bold {border_style}]{title}[/]", border_style=border_style, box=box.ROUNDED, padding=(0, 2)))


def print_summary_table(title: str, columns: Sequence[str], rows: Sequence[Sequence[str]], footer: Optional[str] = None, border_style: str = "green"):
    """Menampilkan tabel ringkasan hasil akhir berwarna."""
    if not HAS_RICH:
        print("=" * 65)
        print(f"  {title}")
        print("=" * 65)
        for r in rows:
            print("  " + " | ".join(str(x) for x in r))
        if footer:
            print(f"  {footer}")
        print("=" * 65)
        return

    tbl = Table(
        title=f"[bold {border_style}]{title}[/]",
        box=box.ROUNDED,
        border_style=border_style,
        header_style="bold bright_white on grey15",
        show_lines=False,
        expand=True,
    )
    for col in columns:
        tbl.add_column(col)
    for r in rows:
        tbl.add_row(*[str(x) for x in r])

    console.print()
    console.print(tbl)
    if footer:
        console.print(f" [bold green]✓[/] [bright_white]{footer}[/]\n")


def ok(msg: str):
    if HAS_RICH:
        console.print(f" [bold green]✓[/] {msg}")
    else:
        print(f" [✓] {msg}")


def info(msg: str):
    if HAS_RICH:
        console.print(f" [bold cyan]•[/] {msg}")
    else:
        print(f" [*] {msg}")


def warn(msg: str):
    if HAS_RICH:
        console.print(f" [bold yellow]![/] [yellow]{msg}[/]")
    else:
        print(f" [!] {msg}")


def err(msg: str):
    if HAS_RICH:
        console.print(f" [bold red]✗[/] [red]{msg}[/]")
    else:
        print(f" [x] {msg}")


def rule(color: str = "bright_black"):
    if HAS_RICH:
        console.rule(style=color)
    else:
        print("-" * 65)


def resolve_module_paths(base_dir, default_links: Optional[str] = None):
    """Mengembalikan (data_dir, output_dir, links_file, is_isolated) untuk mode Aplikasi_Downloader."""
    from pathlib import Path
    b = Path(base_dir)
    env_data = os.environ.get("SMD_DATA_DIR", "").strip()
    env_out = os.environ.get("SMD_OUTPUT_DIR", "").strip()
    env_links = os.environ.get("SMD_LINKS_FILE", "").strip()
    is_iso = bool(env_data or env_out or os.environ.get("SMD_ISOLATED_APP", "").strip())
    data_dir = Path(env_data) if env_data else b
    out_dir = Path(env_out) if env_out else (b / "Hasil_Download")
    links_file = Path(env_links) if env_links else ((data_dir / default_links) if default_links else None)
    if env_data:
        data_dir.mkdir(parents=True, exist_ok=True)
    if env_links and links_file is not None:
        links_file.parent.mkdir(parents=True, exist_ok=True)
    return data_dir, out_dir, links_file, is_iso
