# -*- coding: utf-8 -*-
"""
Social Media Downloader — Local Web UI Server
=============================================
Server HTTP lokal berbasis Python stdlib (127.0.0.1) untuk antarmuka grafis ringan
di browser yang terhubung langsung ke engine unduhan pada setiap modul repositori.
"""

import os
import re
import sys
import json
import time
import shutil
import socket
import threading
import subprocess
import webbrowser
import importlib.util
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from typing import Dict, Any, List, Optional

ROOT_DIR = Path(__file__).resolve().parent
HTML_FILE = ROOT_DIR / "web_ui.html"

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

COOKIE_MAP: List[Dict[str, Any]] = [
    {
        "key": "ig",
        "label": "Instagram",
        "file": ROOT_DIR / "Instagram_Downloader" / "3_Unduh_Semua_Postingan_dan_Rentang_Waktu" / "input_cookie.txt",
        "session_user": ROOT_DIR / "Instagram_Downloader" / "3_Unduh_Semua_Postingan_dan_Rentang_Waktu" / "session_user.txt",
        "session_dat": ROOT_DIR / "Instagram_Downloader" / "3_Unduh_Semua_Postingan_dan_Rentang_Waktu" / "session.dat",
        "token_hint": "sessionid",
    },
    {
        "key": "x",
        "label": "X / Twitter",
        "file": ROOT_DIR / "Twitter_X_Downloader" / "1_Unduh_Banyak_Link" / "input_cookie.txt",
        "token_hint": "auth_token",
    },
    {
        "key": "tb",
        "label": "TeraBox",
        "file": ROOT_DIR / "TeraBox_Downloader" / "input_cookie.txt",
        "token_hint": "ndus",
    },
    {
        "key": "yt",
        "label": "YouTube",
        "file": ROOT_DIR / "YouTube_Downloader" / "1_Unduh_Banyak_Link" / "input_cookie.txt",
        "token_hint": None,
    },
    {
        "key": "tt",
        "label": "TikTok",
        "file": ROOT_DIR / "TikTok_Downloader" / "1_Unduh_Banyak_Link" / "input_cookie.txt",
        "token_hint": None,
    },
    {
        "key": "mrm",
        "label": "MyReadingManga",
        "file": ROOT_DIR / "MyReadingManga_Downloader" / "input_cookie.txt",
        "token_hint": "cf_clearance",
    },
]

HISTORY_SOURCES = [
    ("YouTube", ROOT_DIR / "YouTube_Downloader" / "1_Unduh_Banyak_Link" / "Hasil_Download"),
    ("YouTube", ROOT_DIR / "YouTube_Downloader" / "2_Unduh_Channel_dan_Rentang_Waktu" / "Hasil_Download"),
    ("Instagram", ROOT_DIR / "Instagram_Downloader" / "3_Unduh_Semua_Postingan_dan_Rentang_Waktu" / "Hasil_Download"),
    ("Instagram", ROOT_DIR / "Instagram_Downloader" / "1_Filter_Berdasarkan_Keyword" / "Hasil_Download"),
    ("Instagram", ROOT_DIR / "Instagram_Downloader" / "2_Unduh_Banyak_Link" / "Hasil_Download"),
    ("X", ROOT_DIR / "Twitter_X_Downloader" / "1_Unduh_Banyak_Link" / "Hasil_Download"),
    ("X", ROOT_DIR / "Twitter_X_Downloader" / "2_Unduh_Profil_dan_Rentang_Waktu" / "Hasil_Download"),
    ("TikTok", ROOT_DIR / "TikTok_Downloader" / "1_Unduh_Banyak_Link" / "Hasil_Download"),
    ("TikTok", ROOT_DIR / "TikTok_Downloader" / "2_Unduh_Profil_dan_Rentang_Waktu" / "Hasil_Download"),
    ("Web", ROOT_DIR / "Universal_Video_Downloader" / "Hasil_Download"),
    ("TeraBox", ROOT_DIR / "TeraBox_Downloader" / "Hasil_Download"),
    ("MRM", ROOT_DIR / "MyReadingManga_Downloader" / "Hasil_Download"),
]

TASKS_LOCK = threading.Lock()
TASKS: List[Dict[str, Any]] = []
ENGINE_SUMMARY = ""


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _detect_engines() -> str:
    parts = []
    for mod, label in [("yt_dlp", "yt-dlp"), ("gallery_dl", "gallery-dl"), ("instaloader", "instaloader")]:
        try:
            m = __import__(mod)
            ver = getattr(m, "__version__", "")
            parts.append(f"{label} {ver}".strip())
        except Exception:
            pass
    if shutil.which("aria2c"):
        parts.append("aria2c 16T")
    if shutil.which("ffmpeg"):
        parts.append("ffmpeg")
    return " · ".join(parts) if parts else "Python runtime"


def _fmt_size(n: int) -> str:
    val = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if val < 1024.0:
            return f"{val:.1f} {unit}" if unit != "B" else f"{int(val)} B"
        val /= 1024.0
    return f"{val:.2f} TB"


def _fmt_mtime(ts: float) -> str:
    dt = datetime.fromtimestamp(ts)
    today = datetime.now().date()
    if dt.date() == today:
        return dt.strftime("%H:%M")
    return dt.strftime("%d %b")


def classify_line(line: str) -> str:
    s = line.strip().lower()
    if s.startswith("@") and " " not in s:
        return "Instagram"
    from urllib.parse import urlparse
    host = urlparse(s).netloc.split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    if host == "instagram.com" or host.endswith(".instagram.com"):
        return "Instagram"
    if host in ("x.com", "twitter.com", "fxtwitter.com", "vxtwitter.com", "fixupx.com") or host.endswith((".x.com", ".twitter.com")):
        return "X"
    if host == "tiktok.com" or host.endswith(".tiktok.com"):
        return "TikTok"
    if host in ("youtube.com", "youtu.be", "m.youtube.com") or host.endswith(".youtube.com"):
        return "YouTube"
    if any(k in host for k in ("terabox", "1024tera", "terafileshare", "mirrobox", "nephobox")):
        return "TeraBox"
    if "myreadingmanga.info" in host:
        return "MRM"
    return "Web"


def read_accounts_state() -> List[Dict[str, Any]]:
    out = []
    for entry in COOKIE_MAP:
        f = entry["file"]
        raw = ""
        has_data = False
        detail = "—"
        if f.exists():
            raw = f.read_text(encoding="utf-8-sig", errors="ignore").lstrip("\ufeff")
            active_lines = [l.strip() for l in raw.splitlines() if l.strip() and not l.strip().startswith("#")]
            if active_lines:
                has_data = True
                hint = entry.get("token_hint")
                has_hint = (not hint) or any(hint in l for l in active_lines)
                dt_str = _fmt_mtime(f.stat().st_mtime)
                detail = f"{hint or 'cookie'} · {dt_str}" if has_hint else f"{len(active_lines)} baris · {dt_str}"

        ok = False
        warn = False
        status = "Kosong"
        if entry["key"] == "ig":
            u_f, s_f = entry.get("session_user"), entry.get("session_dat")
            if u_f and s_f and u_f.exists() and s_f.exists():
                uname = u_f.read_text(encoding="utf-8", errors="ignore").strip()
                if uname:
                    status = f"@{uname}"
                    ok = True
                    has_data = True
            if not ok and has_data:
                status = "Cookie siap"
                ok = True
        elif entry["key"] == "mrm" and has_data:
            status = "TLS Browser"
            warn = True
        elif has_data:
            status = "Aktif"
            ok = True

        out.append({
            "key": entry["key"],
            "label": entry["label"],
            "detail": detail,
            "status": status,
            "ok": ok,
            "warn": warn,
            "has_data": has_data,
            "file_rel": str(f.relative_to(ROOT_DIR)),
            "raw": raw,
        })
    return out


def read_history_items(limit: int = 80) -> List[Dict[str, Any]]:
    found = []
    for src, folder in HISTORY_SOURCES:
        if not folder.exists():
            continue
        for root, _, files in os.walk(folder):
            for name in files:
                if name.endswith((".part", ".ytdl", ".aria2", ".tmp")):
                    continue
                fp = Path(root) / name
                try:
                    st = fp.stat()
                    if st.st_size < 100:
                        continue
                    rel_open = str(fp.parent.relative_to(ROOT_DIR))
                    rel_name = str(fp.relative_to(folder))
                    found.append((st.st_mtime, {
                        "source": src,
                        "name": rel_name,
                        "folder": str(folder.parent.name),
                        "size": _fmt_size(st.st_size),
                        "mtime": _fmt_mtime(st.st_mtime),
                        "open_rel": rel_open,
                    }))
                except Exception:
                    continue
    found.sort(key=lambda x: x[0], reverse=True)
    return [item for _, item in found[:limit]]


def _update_task(task: Dict[str, Any], **kwargs):
    with TASKS_LOCK:
        task.update(kwargs)


def _run_ytdlp_cmd(task: Dict[str, Any], cmd: List[str], cwd: Path, total_items: int) -> bool:
    proc = subprocess.Popen(
        cmd, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", bufsize=1,
    )
    with TASKS_LOCK:
        task["_proc"] = proc

    done_items = 0
    last_err = ""
    for raw_line in proc.stdout:
        if task["_stop"].is_set():
            proc.terminate()
            break
        line = raw_line.strip()
        if not line:
            continue
        m = re.search(r"\[download\]\s+(\d+(?:\.\d+)?)%.*?(?:at\s+(\S+)|ETA|$)", line)
        if m:
            pct = float(m.group(1))
            spd = m.group(2) or "…"
            _update_task(task, percent=pct, prog_left=spd, prog_right=f"{pct:.0f}%", speed=spd)
        elif "[download] Destination:" in line:
            fname = Path(line.split("Destination:", 1)[1].strip()).name
            _update_task(task, subtitle=fname)
        elif "already been recorded" in line or "has already been downloaded" in line:
            done_items += 1
            _update_task(task, percent=min(100, (done_items / max(total_items, 1)) * 100), prog_left=f"{done_items}/{total_items}", prog_right="ada")
        elif "ERROR:" in line:
            last_err = line.split("ERROR:", 1)[1].strip()[:90]

    proc.wait()
    with TASKS_LOCK:
        task["_proc"] = None
    if last_err and proc.returncode != 0:
        _update_task(task, subtitle=last_err)
    return proc.returncode == 0


def _run_worker(task: Dict[str, Any]):
    payload = task["payload"]
    source = task["source"]
    lines: List[str] = payload["lines"]
    media_filter: str = payload.get("media", "semua")
    date_from: str = payload.get("date_from", "")
    date_to: str = payload.get("date_to", "")

    _update_task(task, status="active", prog_left="mulai", prog_right="0%")
    try:
        if source == "Instagram":
            ig_dir = ROOT_DIR / "Instagram_Downloader" / "3_Unduh_Semua_Postingan_dan_Rentang_Waktu"
            ig_post_dir = ROOT_DIR / "Instagram_Downloader" / "2_Unduh_Banyak_Link"
            is_profile = any("/p/" not in u and "/reel/" not in u and "/tv/" not in u for u in lines)
            if is_profile:
                mod = _load_module("ig_prof_web", ig_dir / "ig_profile_downloader.py")
                d_from = mod.parse_date_filter(date_from) if date_from else None
                d_to = mod.parse_date_filter(date_to) if date_to else None
                ldr = mod.get_instaloader_instance(save_caption=False, media_type=media_filter)
                out_root = ig_dir / "Hasil_Download"
                out_root.mkdir(parents=True, exist_ok=True)
                _update_task(task, output_rel=str(out_root.relative_to(ROOT_DIR)))

                ok_any = False
                for u_raw in lines:
                    if task["_stop"].is_set():
                        break
                    uname = mod.extract_username(u_raw)
                    if not uname:
                        continue
                    prof = mod.instaloader.Profile.from_username(ldr.context, uname)
                    try:
                        total_p = prof.mediacount or 0
                    except Exception:
                        total_p = 0
                    target_dir = out_root / uname
                    target_dir.mkdir(parents=True, exist_ok=True)
                    scanned = 0
                    for post in prof.get_posts():
                        if task["_stop"].is_set():
                            break
                        scanned += 1
                        pdt = post.date_local.date()
                        if d_to and pdt > d_to:
                            continue
                        if d_from and pdt < d_from:
                            break
                        if media_filter == "video" and (post.typename == "GraphImage" or (not post.is_video and post.typename != "GraphSidecar")):
                            continue
                        if media_filter == "foto" and post.typename == "GraphVideo":
                            continue
                        pct = (scanned / total_p * 100) if total_p else min(95, scanned)
                        _update_task(
                            task,
                            subtitle=f"@{uname} · {post.shortcode}",
                            percent=pct,
                            prog_left=f"{scanned}/{total_p or '?'}",
                            prog_right=f"{pct:.0f}%",
                        )
                        ldr.download_post(post, target=target_dir)
                        ok_any = True
                        time.sleep(3.5 if scanned % 15 else 22.0)

                if task["_stop"].is_set():
                    _update_task(task, status="paused")
                else:
                    _update_task(task, status="done" if ok_any else "failed", percent=100 if ok_any else 0, prog_right="100%" if ok_any else "—")
            else:
                mod = _load_module("ig_mass_web", ig_post_dir / "ig_mass_downloader.py")
                ldr = mod.get_instaloader_instance()
                out_root = ig_post_dir / "Hasil_Download"
                out_root.mkdir(parents=True, exist_ok=True)
                _update_task(task, output_rel=str(out_root.relative_to(ROOT_DIR)))
                done = 0
                for idx, u in enumerate(lines, 1):
                    if task["_stop"].is_set():
                        break
                    sc = mod.extract_shortcode(u)
                    if sc:
                        p = mod.instaloader.Post.from_shortcode(ldr.context, sc)
                        ldr.download_post(p, target=out_root)
                        done += 1
                    pct = (idx / len(lines)) * 100
                    _update_task(task, percent=pct, prog_left=f"{idx}/{len(lines)}", prog_right=f"{pct:.0f}%")
                _update_task(task, status="paused" if task["_stop"].is_set() else ("done" if done else "failed"))

        elif source == "X":
            is_prof = any("/status/" not in u for u in lines)
            mod_dir = ROOT_DIR / "Twitter_X_Downloader" / ("2_Unduh_Profil_dan_Rentang_Waktu" if is_prof else "1_Unduh_Banyak_Link")
            mod = _load_module("x_web", mod_dir / ("profile_downloader.py" if is_prof else "downloader.py"))
            cf = mod.prepare_clean_cookie_file()
            out_dir = mod_dir / "Hasil_Download"
            out_dir.mkdir(parents=True, exist_ok=True)
            _update_task(task, output_rel=str(out_dir.relative_to(ROOT_DIR)))

            done = 0
            for idx, raw_u in enumerate(lines, 1):
                if task["_stop"].is_set():
                    break
                target_u = f"https://x.com/{mod.extract_username(raw_u)}/media" if is_prof and mod.extract_username(raw_u) else mod.clean_url(raw_u)
                cmd = [sys.executable, "-m", "gallery_dl", "-d", str(out_dir), "--download-archive", str(mod_dir / "download_history.txt"), "--no-mtime"]
                if cf:
                    cmd.extend(["--cookies", str(cf)])
                cmd.append(target_u)
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
                with TASKS_LOCK:
                    task["_proc"] = proc
                for gl in proc.stdout:
                    if task["_stop"].is_set():
                        proc.terminate()
                        break
                    gs = gl.strip()
                    if gs:
                        _update_task(task, subtitle=Path(gs.lstrip("# ")).name[:70])
                proc.wait()
                if proc.returncode == 0:
                    done += 1
                pct = (idx / len(lines)) * 100
                _update_task(task, percent=pct, prog_left=f"{idx}/{len(lines)}", prog_right=f"{pct:.0f}%")
            _update_task(task, status="paused" if task["_stop"].is_set() else ("done" if done else "failed"), _proc=None)

        elif source in ("YouTube", "Web", "TikTok"):
            if source == "YouTube":
                is_ch = any("/@" in u or "/channel/" in u or "/c/" in u for u in lines)
                mod_dir = ROOT_DIR / "YouTube_Downloader" / ("2_Unduh_Channel_dan_Rentang_Waktu" if is_ch else "1_Unduh_Banyak_Link")
                mod = _load_module("yt_web", mod_dir / ("channel_downloader.py" if is_ch else "downloader.py"))
                cf = mod.prepare_clean_cookie_file()
                urls = [mod.clean_url(u) for u in lines]
            elif source == "TikTok":
                is_prof = any("/video/" not in u and "/photo/" not in u and "vt.tiktok" not in u and "vm.tiktok" not in u for u in lines)
                mod_dir = ROOT_DIR / "TikTok_Downloader" / ("2_Unduh_Profil_dan_Rentang_Waktu" if is_prof else "1_Unduh_Banyak_Link")
                mod = _load_module("tt_web", mod_dir / ("profile_downloader.py" if is_prof else "downloader.py"))
                cf = mod.prepare_clean_cookie_file()
                urls = [mod.extract_profile_info(u)[1] if is_prof else mod.clean_url(u) for u in lines]
            else:
                mod_dir = ROOT_DIR / "Universal_Video_Downloader"
                mod = _load_module("uni_web", mod_dir / "universal_downloader.py")
                cf = mod.prepare_clean_cookie_file()
                urls = [mod.clean_url(u) for u in lines]

            out_dir = mod_dir / "Hasil_Download"
            out_dir.mkdir(parents=True, exist_ok=True)
            _update_task(task, output_rel=str(out_dir.relative_to(ROOT_DIR)))

            cmd = [
                sys.executable, "-m", "yt_dlp", "--newline", "--continue", "--no-part",
                "--download-archive", str(mod_dir / "download_history.txt"),
                "-N", "16", "--buffer-size", "64K", "--http-chunk-size", "10M",
                "--merge-output-format", "mp4",
                "-f", "bestvideo*+bestaudio/best",
                "-o", str(out_dir / "%(title)s [%(id)s].%(ext)s"),
            ]
            if source == "Web":
                cmd.extend(["--extractor-args", "generic:impersonate"])
            if date_from:
                cmd.extend(["--dateafter", re.sub(r"[^\d]", "", date_from)])
            if date_to:
                cmd.extend(["--datebefore", re.sub(r"[^\d]", "", date_to)])
            if cf:
                cmd.extend(["--cookies", str(cf)])
            cmd.extend(urls)

            ok = _run_ytdlp_cmd(task, cmd, mod_dir, len(urls))
            if task["_stop"].is_set():
                _update_task(task, status="paused")
            elif ok:
                _update_task(task, status="done", percent=100, prog_right="100%")
            else:
                _update_task(task, status="failed")

        elif source == "TeraBox":
            tb_dir = ROOT_DIR / "TeraBox_Downloader"
            mod = _load_module("tb_web", tb_dir / "terabox_downloader.py")
            cookies = mod.parse_cookies()
            sess = mod.create_session(cookies)
            hist = mod.load_history()
            _update_task(task, output_rel=str((tb_dir / "Hasil_Download").relative_to(ROOT_DIR)))
            done = 0
            for idx, u in enumerate(lines, 1):
                if task["_stop"].is_set():
                    break
                _update_task(task, subtitle=f"Mengambil metadata {idx}/{len(lines)}…")
                if mod.process_single_link(sess, u, cookies, hist):
                    done += 1
                pct = (idx / len(lines)) * 100
                _update_task(task, percent=pct, prog_left=f"{idx}/{len(lines)}", prog_right=f"{pct:.0f}%")
            _update_task(task, status="paused" if task["_stop"].is_set() else ("done" if done else "failed"))

        elif source == "MRM":
            mrm_dir = ROOT_DIR / "MyReadingManga_Downloader"
            mod = _load_module("mrm_web", mrm_dir / "mrm_downloader.py")
            cookies, ua = mod.load_cookies_and_ua()
            sess = mod.requests.Session(impersonate="chrome131")
            sess.headers.update({"User-Agent": ua, "Accept-Language": "en-US,en;q=0.9"})
            for k, v in cookies.items():
                sess.cookies.set(k, v, domain=".myreadingmanga.info", path="/")
            out_dir = mrm_dir / "Hasil_Download"
            out_dir.mkdir(parents=True, exist_ok=True)
            _update_task(task, output_rel=str(out_dir.relative_to(ROOT_DIR)))
            done = 0
            for idx, u in enumerate(lines, 1):
                if task["_stop"].is_set():
                    break
                if mod.process_manga(sess, u):
                    done += 1
                else:
                    _update_task(task, subtitle="Diblokir Cloudflare (403 Verification Required)")
                pct = (idx / len(lines)) * 100
                _update_task(task, percent=pct, prog_left=f"{idx}/{len(lines)}", prog_right=f"{pct:.0f}%")
            _update_task(task, status="paused" if task["_stop"].is_set() else ("done" if done else "failed"))

    except Exception as exc:
        _update_task(task, status="failed", subtitle=str(exc)[:110], prog_right="—")


def enqueue_lines(raw_lines: List[str], media: str, date_from: str, date_to: str):
    groups: Dict[str, List[str]] = {}
    for l in raw_lines:
        clean = l.strip().lstrip("\ufeff").strip()
        if not clean or clean.startswith("#"):
            continue
        src = classify_line(clean)
        groups.setdefault(src, []).append(clean)

    for src, urls in groups.items():
        tid = f"t-{int(time.time()*1000)}-{len(TASKS)}"
        task = {
            "id": tid,
            "source": src,
            "title": urls[0] if len(urls) == 1 else f"{len(urls)} tautan ({urls[0][:38]}…)",
            "subtitle": f"{len(urls)} item · {media}" if src == "Instagram" else f"{len(urls)} item",
            "percent": 0.0,
            "prog_left": f"0/{len(urls)}",
            "prog_right": "0%",
            "speed": "0 B/s",
            "status": "queued",
            "output_rel": "",
            "payload": {"lines": urls, "media": media, "date_from": date_from, "date_to": date_to},
            "_stop": threading.Event(),
            "_proc": None,
        }
        with TASKS_LOCK:
            TASKS.insert(0, task)
        threading.Thread(target=_run_worker, args=(task,), daemon=True).start()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send_json(self, code: int, obj: Any):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0 or length > 2_000_000:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            html = HTML_FILE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        elif self.path == "/api/state":
            with TASKS_LOCK:
                pub_tasks = [
                    {k: v for k, v in t.items() if not k.startswith("_") and k != "payload"}
                    for t in TASKS
                ]
                active_spd = next((t.get("speed", "0 B/s") for t in TASKS if t["status"] == "active" and t.get("speed") != "0 B/s"), "0 B/s")
            self._send_json(200, {
                "root": str(ROOT_DIR),
                "engines": ENGINE_SUMMARY,
                "total_speed": active_spd,
                "tasks": pub_tasks,
                "accounts": read_accounts_state(),
            })
        elif self.path == "/api/history":
            self._send_json(200, {"items": read_history_items()})
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        data = self._read_json()
        if self.path == "/api/add":
            lines = data.get("lines", [])
            enqueue_lines(lines, data.get("media", "semua"), data.get("date_from", ""), data.get("date_to", ""))
            self._send_json(200, {"ok": True})
        elif self.path == "/api/task":
            tid, act = data.get("id"), data.get("action")
            with TASKS_LOCK:
                t = next((x for x in TASKS if x["id"] == tid), None)
                if t:
                    if act == "pause":
                        t["_stop"].set()
                        if t.get("_proc"):
                            try:
                                t["_proc"].terminate()
                            except Exception:
                                pass
                        t["status"] = "paused"
                    elif act == "retry":
                        t["_stop"].clear()
                        t["status"] = "queued"
                        t["percent"] = 0
                        threading.Thread(target=_run_worker, args=(t,), daemon=True).start()
                    elif act == "remove":
                        t["_stop"].set()
                        TASKS.remove(t)
            self._send_json(200, {"ok": True})
        elif self.path == "/api/cookies":
            key, content = data.get("key"), data.get("content", "")
            entry = next((c for c in COOKIE_MAP if c["key"] == key), None)
            if not entry:
                self._send_json(400, {"error": "Unknown key"})
                return
            entry["file"].parent.mkdir(parents=True, exist_ok=True)
            entry["file"].write_text(content.strip() + "\n", encoding="utf-8")
            # Jika cookie IG diganti, hapus session.dat usang agar cookie baru langsung dipakai
            if key == "ig":
                for stale in (entry.get("session_dat"), entry.get("session_user")):
                    if stale and stale.exists():
                        try:
                            stale.unlink()
                        except Exception:
                            pass
            self._send_json(200, {"ok": True})
        elif self.path == "/api/open_folder":
            rel = data.get("path", "")
            target = (ROOT_DIR / rel).resolve() if rel else ROOT_DIR
            if not target.is_relative_to(ROOT_DIR):
                self._send_json(403, {"error": "Forbidden path"})
                return
            target.mkdir(parents=True, exist_ok=True)
            if os.name == "nt":
                os.startfile(str(target))
            self._send_json(200, {"ok": True})
        else:
            self._send_json(404, {"error": "Not found"})


def pick_port(start: int = 8765) -> int:
    for port in range(start, start + 15):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return 0


def main():
    global ENGINE_SUMMARY
    ENGINE_SUMMARY = _detect_engines()
    port = pick_port(8765)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print("=" * 60)
    print(f" Downloader Web UI aktif di: {url}")
    print(" Tutup jendela terminal ini atau tekan Ctrl+C untuk berhenti.")
    print("=" * 60)
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
