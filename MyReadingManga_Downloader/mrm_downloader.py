"""
MyReadingManga PDF Downloader (Full Original Resolution)
=======================================================
Mengunduh seluruh halaman manga/komik (otomatis mengikuti pagination halaman 1, 2, 3, ...)
dalam resolusi tinggi asli lalu menggabungkannya menjadi 1 file .pdf rapi siap baca.
"""

import io
import os
import re
import sys
import time
import html as html_lib
from pathlib import Path
from urllib.parse import urljoin, urlparse, urlunparse, parse_qs, urlencode
from typing import List, Tuple, Dict, Optional

_ui_root = Path(__file__).resolve().parent.parent / "Aplikasi_Downloader"
if str(_ui_root) not in sys.path:
    sys.path.insert(0, str(_ui_root))
from tema_warna_terminal import print_banner, print_kv_panel, print_summary_table, resolve_module_paths

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

try:
    from curl_cffi import requests
except ImportError:
    import subprocess
    print("[*] Memasang library curl_cffi...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "curl_cffi>=0.7.0"])
    from curl_cffi import requests

try:
    from PIL import Image
except ImportError:
    import subprocess
    print("[*] Memasang library Pillow...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow>=10.0.0"])
    from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
_DATA_DIR, OUTPUT_DIR, LINKS_FILE, _ISOLATED_APP = resolve_module_paths(BASE_DIR, "input_links.txt")
COOKIE_FILE = _DATA_DIR / "input_cookie.txt"
HISTORY_FILE = _DATA_DIR / "download_history.txt"

DEFAULT_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

SKIP_URL_PATTERNS = (
    "data:image/",
    "gravatar.com",
    "wp-emoji",
    "/themes/",
    "/plugins/",
    "doubleclick",
    "googlesyndication",
    "exoclick",
    "juicyads",
    "trafficjunky",
    "popads",
    "favicon",
    "logo",
)


def sanitize_filename(name: str) -> str:
    name = html_lib.unescape(name)
    name = re.sub(r"[\r\n\t]+", " ", name)
    name = re.sub(r'[\\/*?:"<>|]', "_", name)
    name = re.sub(r"[\x00-\x1f\x7f]", "", name).strip(" ._")
    return name[:120] if name else f"manga_{int(time.time())}"


def load_cookies_and_ua() -> Tuple[Dict[str, str], str]:
    """Membaca cookies (Netscape atau raw header) dan optional USER_AGENT dari input_cookie.txt."""
    cookies: Dict[str, str] = {}
    ua = DEFAULT_UA
    if not COOKIE_FILE.exists():
        return cookies, ua

    raw = COOKIE_FILE.read_text(encoding="utf-8-sig", errors="ignore").lstrip("\ufeff")
    for line in raw.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.upper().startswith("USER_AGENT="):
            val = s.split("=", 1)[1].strip().strip("\"'")
            if val:
                ua = val
            continue
        if "\t" in s:
            parts = s.split("\t")
            if len(parts) >= 7:
                cookies[parts[5].strip()] = parts[6].strip()
        elif "=" in s:
            if s.lower().startswith("cookie:"):
                s = s[7:].strip()
            for pair in s.split(";"):
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    if k.strip():
                        cookies[k.strip()] = v.strip().strip("\"'")
    return cookies, ua


def load_links() -> List[str]:
    if not LINKS_FILE.exists():
        LINKS_FILE.write_text("# Tempelkan link manga MyReadingManga di sini (1 link per baris)\n", encoding="utf-8")
        return []
    links: List[str] = []
    with open(LINKS_FILE, "r", encoding="utf-8-sig", errors="ignore") as f:
        for line in f:
            s = line.strip().lstrip("\ufeff").strip()
            if s and not s.startswith("#") and re.match(r"^https?://", s, re.I):
                if s not in links:
                    links.append(s)
    return links


def load_history() -> set:
    if not HISTORY_FILE.exists():
        return set()
    return set(l.strip() for l in HISTORY_FILE.read_text(encoding="utf-8-sig", errors="ignore").splitlines() if l.strip())


def append_history(url: str):
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(url + "\n")


def normalize_page_url(url: str) -> str:
    """Menormalisasi URL ke halaman 1 jika pengguna menempelkan link halaman tengah."""
    parsed = urlparse(url.strip())
    path = re.sub(r"/\d+/?$", "/", parsed.path.rstrip("/") + "/")
    return urlunparse((parsed.scheme, parsed.netloc, path, "", parsed.query, ""))


def upgrade_image_url(url: str) -> str:
    """Memaksimalkan resolusi URL gambar (hapus parameter resize WordPress/Blogger)."""
    url = html_lib.unescape(url.strip())
    # Blogger / googleusercontent full original (=s0)
    url = re.sub(r"([/=])s\d+(?:-[a-zA-Z0-9_-]+)?(?=/|$)", r"\1s0", url)
    # WordPress JetPack / i0.wp.com query resize params
    parsed = urlparse(url)
    if parsed.query:
        qs = parse_qs(parsed.query, keep_blank_values=True)
        for k in ("w", "h", "resize", "fit", "quality", "q"):
            qs.pop(k, None)
        new_q = urlencode(qs, doseq=True)
        url = urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, new_q, parsed.fragment))
    # Hapus suffix ukuran WordPress seperti -720x1024.jpg -> .jpg
    url = re.sub(r"-\d{2,4}x\d{2,4}(\.(?:jpe?g|png|webp))$", r"\1", url, flags=re.I)
    return url


def pick_best_src_from_tag(tag_html: str, page_url: str) -> Optional[str]:
    """Mengambil sumber gambar resolusi tertinggi dari tag <img>."""
    attrs: Dict[str, str] = {}
    for m in re.finditer(r'([a-zA-Z0-9_-]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', tag_html):
        attrs[m.group(1).lower()] = m.group(2) if m.group(2) is not None else m.group(3)

    cls = attrs.get("class", "").lower()
    if any(bad in cls for bad in ("avatar", "emoji", "logo", "related")):
        return None
    if attrs.get("width") in ("1", "0") or attrs.get("height") in ("1", "0"):
        return None

    candidate = None
    # Prioritaskan srcset paling besar jika tersedia
    srcset = attrs.get("data-srcset") or attrs.get("srcset")
    if srcset:
        best_w = -1
        for part in srcset.split(","):
            tokens = part.strip().split()
            if not tokens:
                continue
            u = tokens[0]
            w = 0
            if len(tokens) > 1 and tokens[1].endswith("w"):
                try:
                    w = int(tokens[1][:-1])
                except ValueError:
                    w = 0
            if w > best_w:
                best_w = w
                candidate = u

    for key in ("data-original", "data-lazy-src", "data-src", "data-cfsrc", "src"):
        val = attrs.get(key, "").strip()
        if val and not val.startswith("data:image/"):
            if not candidate or (key in ("data-original", "data-lazy-src", "data-src") and "wp-content" not in candidate):
                candidate = val
            break

    if not candidate:
        return None

    full_url = urljoin(page_url, candidate)
    low = full_url.lower()
    if any(p in low for p in SKIP_URL_PATTERNS):
        return None
    return upgrade_image_url(full_url)


def extract_title_and_images_and_next(html_text: str, page_url: str, base_post_url: str) -> Tuple[str, List[str], List[str]]:
    """Ekstrak judul, daftar gambar resolusi tinggi, dan tautan halaman berikutnya."""
    title = ""
    t_match = re.search(r"<h1[^>]*class=[\"'][^\"']*entry-title[^\"']*[\"'][^>]*>(.*?)</h1>", html_text, re.S | re.I)
    if not t_match:
        t_match = re.search(r"<title>(.*?)</title>", html_text, re.S | re.I)
    if t_match:
        title = re.sub(r"<[^>]+>", "", t_match.group(1)).strip()
        title = re.sub(r"\s*[-|–]\s*MyReadingManga.*$", "", title, flags=re.I)

    # Fokus ke konten utama artikel agar iklan sidebar/related post tidak ikut terunduh
    content_match = re.search(
        r"<div[^>]*class=[\"'][^\"']*entry-content[^\"']*[\"'][^>]*>(.*?)(?:<footer[^>]*class=[\"'][^\"']*entry-footer|<div[^>]*class=[\"'][^\"']*(?:yarpp-related|sharedaddy|jp-relatedposts))",
        html_text,
        re.S | re.I,
    )
    body = content_match.group(1) if content_match else html_text

    # Pisahkan blok pagination terlebih dahulu agar bersih
    pag_urls: List[str] = []
    for pag_m in re.finditer(r"<div[^>]*class=[\"'][^\"']*(?:entry-pagination|page-links|pagination)[^\"']*[\"'][^>]*>(.*?)</div>", html_text, re.S | re.I):
        for href_m in re.finditer(r'href\s*=\s*["\']([^"\']+)["\']', pag_m.group(1), re.I):
            u = urljoin(page_url, html_lib.unescape(href_m.group(1)))
            if u.startswith(base_post_url.rstrip("/")) and re.search(r"/\d+/?$", urlparse(u).path):
                if u not in pag_urls:
                    pag_urls.append(u)

    # Ekstrak seluruh tag <img> di konten
    images: List[str] = []
    for img_m in re.finditer(r"<img\b[^>]*>", body, re.I):
        src = pick_best_src_from_tag(img_m.group(0), page_url)
        if src and src not in images:
            images.append(src)

    return title, images, pag_urls


def fetch_html(session, url: str, referer: str = "https://myreadingmanga.info/") -> Optional[str]:
    try:
        r = session.get(url, headers={"Referer": referer, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"}, timeout=25)
        if r.status_code == 403 or "Verification Required" in r.text or "cf-challenge" in r.text:
            print("     [!] Terblokir gate anti-bot / Cloudflare (403 Verification Required).")
            print("         Solusi: Buka https://myreadingmanga.info di Chrome/Edge -> selesaikan verifikasi")
            print("         -> ekspor cookie terbaru ke 'input_cookie.txt' lewat BUKA_INPUT_COOKIE.bat.")
            return None
        if r.status_code != 200:
            print(f"     [x] HTTP {r.status_code} saat mengambil: {url}")
            return None
        return r.text
    except Exception as e:
        print(f"     [x] Gagal koneksi ke {url}: {e}")
        return None


def download_image_as_rgb(session, img_url: str, referer: str) -> Optional[Image.Image]:
    """Mengunduh gambar resolusi asli dan mengonversinya menjadi RGB siap PDF tanpa downscale."""
    for attempt in range(2):
        try:
            r = session.get(img_url, headers={"Referer": referer, "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8"}, timeout=30)
            if r.status_code != 200 or len(r.content) < 1000:
                continue
            im = Image.open(io.BytesIO(r.content))
            im.load()
            # Skip ikon/banner kecil jika bukan halaman komik (misal tracker/button < 150px)
            if im.width < 150 or im.height < 150:
                return None
            if im.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", im.size, (255, 255, 255))
                if im.mode == "P":
                    im = im.convert("RGBA")
                bg.paste(im, mask=im.split()[-1] if "A" in im.mode else None)
                return bg
            if im.mode != "RGB":
                return im.convert("RGB")
            return im
        except Exception:
            if attempt == 0:
                time.sleep(1)
    return None


def process_manga(session, raw_url: str) -> bool:
    base_url = normalize_page_url(raw_url)
    print(f"     [*] Memindai halaman 1: {base_url}")

    html1 = fetch_html(session, base_url)
    if not html1:
        return False

    title, page1_imgs, pag_urls = extract_title_and_images_and_next(html1, base_url, base_url)
    clean_title = sanitize_filename(title or urlparse(base_url).path.strip("/").split("/")[-1])
    pdf_path = OUTPUT_DIR / f"{clean_title}.pdf"

    if pdf_path.exists() and pdf_path.stat().st_size > 10000:
        print(f"     [i] PDF sudah ada di Hasil_Download/{pdf_path.name} (Dilewati).")
        return True

    all_image_urls = list(page1_imgs)
    visited_pages = {base_url.rstrip("/")}

    # Crawl semua halaman lanjutan secara berurutan (2, 3, 4, ...)
    queue = sorted(
        set(u for u in pag_urls if u.rstrip("/") not in visited_pages),
        key=lambda x: int(re.search(r"/(\d+)/?$", urlparse(x).path).group(1)) if re.search(r"/(\d+)/?$", urlparse(x).path) else 9999,
    )

    idx_q = 0
    while idx_q < len(queue):
        next_u = queue[idx_q]
        idx_q += 1
        norm_u = next_u.rstrip("/")
        if norm_u in visited_pages:
            continue
        visited_pages.add(norm_u)
        print(f"     [*] Mengambil halaman lanjutan: {next_u}")
        h_next = fetch_html(session, next_u, referer=base_url)
        if not h_next:
            continue
        _, imgs_n, more_pags = extract_title_and_images_and_next(h_next, next_u, base_url)
        for im_u in imgs_n:
            if im_u not in all_image_urls:
                all_image_urls.append(im_u)
        for mp in more_pags:
            if mp.rstrip("/") not in visited_pages and mp not in queue:
                queue.append(mp)

    if not all_image_urls:
        print("     [x] Tidak ditemukan gambar halaman manga pada tautan ini.")
        return False

    print(f"     [✓] Judul : {clean_title}")
    print(f"     [✓] Total : {len(visited_pages)} halaman web, {len(all_image_urls)} kandidat gambar.")

    rgb_pages: List[Image.Image] = []
    for i, img_u in enumerate(all_image_urls, 1):
        sys.stdout.write(f"\r     [*] Mengunduh gambar [{i}/{len(all_image_urls)}] ...")
        sys.stdout.flush()
        im = download_image_as_rgb(session, img_u, referer=base_url)
        if im is not None:
            rgb_pages.append(im)
    print()

    if not rgb_pages:
        print("     [x] Semua gambar gagal diunduh atau berukuran terlalu kecil.")
        return False

    print(f"     [*] Menggabungkan {len(rgb_pages)} halaman resolusi penuh ke PDF...")
    first, rest = rgb_pages[0], rgb_pages[1:]
    try:
        first.save(str(pdf_path), "PDF", resolution=100.0, save_all=True, append_images=rest)
        size_mb = pdf_path.stat().st_size / (1024 * 1024)
        print(f"     [✓] Tersimpan: {pdf_path.name} ({size_mb:.2f} MB, {len(rgb_pages)} hal)")
        return True
    except Exception as e:
        print(f"     [x] Gagal membuat PDF: {e}")
        return False
    finally:
        for im in rgb_pages:
            im.close()


def main():
    print_banner("MYREADINGMANGA -> HIGH-RES PDF DOWNLOADER", "Auto Multi-Halaman • Resolusi Asli • Native Pillow PDF", accent="bright_magenta")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    cookies, ua = load_cookies_and_ua()

    session = requests.Session(impersonate="chrome131")
    session.headers.update({"User-Agent": ua, "Accept-Language": "en-US,en;q=0.9"})
    if cookies:
        for k, v in cookies.items():
            session.cookies.set(k, v, domain=".myreadingmanga.info", path="/")

    links = load_links()
    if not links:
        print(f"\n[!] '{LINKS_FILE.name}' masih kosong.")
        raw = input("Masukkan link manga (atau Enter untuk keluar): ").strip()
        if not raw:
            return
        links = [raw]

    history = load_history()
    print_kv_panel("KONFIGURASI PDF", [
        ("Cookies", f"Termuat ({len(cookies)} param)" if cookies else "Kosong (isi jika muncul 403)"),
        ("Antrean", f"{len(links)} tautan manga"),
        ("Output PDF", str(OUTPUT_DIR)),
    ], border_style="bright_magenta")

    ok_count = 0
    for idx, url in enumerate(links, 1):
        print(f"[{idx}/{len(links)}] Memproses: {url}")
        norm = normalize_page_url(url)
        if norm in history:
            print("     [-] Sudah pernah diunduh sebelumnya (Dilewati).")
            ok_count += 1
            print("-" * 65)
            continue
        if process_manga(session, url):
            append_history(norm)
            history.add(norm)
            ok_count += 1
        print("-" * 65)

    print_summary_table(
        "RINGKASAN PEMBUATAN PDF",
        ["Total Tautan", "Berhasil", "Folder"],
        [[len(links), f"{ok_count} PDF", OUTPUT_DIR.name]],
        footer=f"Lokasi PDF tersimpan di: {OUTPUT_DIR}",
        border_style="green",
    )


if __name__ == "__main__":
    main()
