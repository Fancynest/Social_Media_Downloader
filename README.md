# Social Media Downloader Suite

Tool otomatisasi pengunduh media untuk **YouTube, Instagram, X (Twitter), dan TikTok** berbasis Python. Ringan, cepat, dan sangat mudah digunakan langsung melalui berkas batch (`.bat`) di Windows.

> **Plug & Play + Aplikasi Terpisah (Web UI & Menu Terminal):** Buka folder `Aplikasi_Downloader/` lalu klik 2x `1_BUKA_TAMPILAN_WEB.bat` untuk **Antarmuka Web Lokal** di browser (`localhost:8765`), atau `2_BUKA_MENU_TERMINAL.bat` untuk **Menu Terminal berwarna**. Semua hasil unduhan (`Aplikasi_Downloader/Hasil_Download/`) serta cookie/riwayatnya (`Aplikasi_Downloader/Data/`) **terpisah total** dari folder skrip lama — atau Anda tetap bisa menjalankan `.bat` di masing-masing folder seperti biasa!

---

## Fitur Utama

### 1. YouTube Downloader
* **Kecepatan Maksimal:** Terhubung langsung ke CDN Google Global Cache (GGC) lokal, mengunduh dengan kecepatan penuh koneksi internet Anda.
* **Kualitas Terbaik (Full HD / 2K / 4K):** Otomatis memilih resolusi video dan audio terbaik lalu digabungkan menjadi format MP4 utuh via FFmpeg.
* **Modul 1 (Banyak Link):** Unduh massal dari daftar link video biasa, Shorts, atau Playlist.
* **Modul 2 (Channel & Rentang Waktu):** Unduh seluruh video dari channel YouTube (`https://www.youtube.com/@NamaChannel`) dengan filter tanggal upload (`DARI_TANGGAL` & `SAMPAI_TANGGAL`).
* **Bypass Batasan Usia (18+):** Mendukung video *Age-Restricted* dan *Members-only* melalui input cookies yang mudah.
* **Anti-Duplikat:** Video yang sudah pernah diunduh akan otomatis dilewati agar hemat kuota.

### 2. Instagram Downloader
* **Modul 1 (Filter Keyword):** Memindai postingan dari profil target dan hanya mengunduh postingan yang memuat kata kunci/hashtag tertentu.
* **Modul 2 (Banyak Link):** Mengunduh puluhan tautan Reel / Postingan sekaligus dari daftar tautan Notepad.
* **Modul 3 (Semua Postingan & Rentang Waktu):** Mengunduh seluruh postingan dari profil target dalam rentang tanggal tertentu (`DARI_TANGGAL` & `SAMPAI_TANGGAL`) tanpa perlu menyaring kata kunci.
* **Mendukung Multi-Slide (Korsel):** Mengunduh seluruh slide foto/video secara lengkap beserta file teks takarirnya.
* **Smart Delay:** Dilengkapi jeda otomatis untuk menjaga koneksi aman dari limit Instagram.

### 3. Twitter / X Downloader
* **Modul 1 (Banyak Link):** Unduh foto kualitas resolusi asli (`?name=orig`) dan video kualitas terbaik dari daftar tautan tweet.
* **Modul 2 (Profil & Rentang Waktu):** Unduh seluruh media feed dari profil target (`https://x.com/username`) dengan filter tanggal tweet (`DARI_TANGGAL` & `SAMPAI_TANGGAL`).
* **Fast Direct Resolver:** Mengunduh media langsung via CDN tanpa browser, serta mendukung cookies untuk konten sensitif/privat.
* **Anti-Duplikat:** Otomatis mendeteksi media yang sudah pernah diunduh agar hemat kuota.

### 4. TikTok Downloader
* **Kualitas Terbaik Bebas Watermark (No-WM):** Mengunduh video TikTok langsung tanpa watermark dalam resolusi Full HD.
* **Mendukung Mode Slide Foto:** Otomatis mengunduh seluruh gambar pada postingan korsel/slide foto TikTok.
* **Modul 1 (Banyak Link):** Unduh massal dari daftar tautan video biasa (`tiktok.com/@user/video/...`), link pendek (`vt.tiktok.com` / `vm.tiktok.com`), atau tautan slide foto.
* **Modul 2 (Profil & Rentang Waktu):** Unduh semua video dari akun TikTok (`https://www.tiktok.com/@username`) dengan filter tanggal upload (`DARI_TANGGAL` & `SAMPAI_TANGGAL`).
* **Bypass Cookies:** Mendukung input cookies untuk akun privat atau konten dengan batasan login.
* **Anti-Duplikat:** Video yang sudah pernah diunduh otomatis dilewati.

### 5. Universal Video Downloader (1000+ Situs Tube/Dewasa/Web)
* **Dukungan Luas:** Mendukung ribuan situs video termasuk BoyfriendTV, xHamster, Pornhub, Xvideos, Dailymotion, Vimeo, Bilibili, Facebook, dll.
* **Auto Domain Normalization:** Otomatis mengubah mirror/proxy domain seperti `xhsocial.com` menjadi domain extractor resmi (`xhamster.com`).
* **Bypass Cloudflare Anti-Bot:** Menggunakan impersonasi TLS browser Chrome via `curl_cffi` untuk menembus proteksi Cloudflare Turnstile/Bot Protection.
* **Akselerasi 16-Thread:** Mengunduh fragmentasi video dengan 16 concurrent threads (`-N 16`), buffer 64K, dan http chunk size 10M untuk kecepatan maksimum.
* **Anti-Duplikat & Resume:** Otomatis mendeteksi file yang sudah pernah diunduh dan mencatat riwayat ke `download_history.txt`.

### 6. TeraBox Master Downloader (16-Thread Accelerated)
* **Kualitas Asli Master (Lossless Bit-for-Bit):** Mengunduh file biner mentah asli (*dlink*) langsung dari bucket penyimpanan TeraBox tanpa re-encoding/kompresi ulang, resolusi asli 1080p/4K bitrate utuh.
* **Bypass Cloudflare & Verifikasi Bot:** Menggunakan `curl_cffi` dengan TLS Chrome fingerprint untuk mengekstrak token dinamis `jsToken` dan `dp-logid` langsung dari HTML halaman share.
* **Dukungan Domain TeraBox Lengkap:** Mendukung `terabox.com`, `teraboxapp.com`, `1024tera.com`, `terafileshare.com`, `mirrobox.com`, `nephobox.com`, `terabox.link`, serta share link dengan proteksi kata sandi (`pwd`).
* **Akselerasi 16-Thread Parallel (aria2c):** Membagi unduhan file menjadi 16 koneksi simultan untuk menyerap bandwidth internet hingga batas maksimal.
* **Fallback Chunked Streaming:** Otomatis beralih ke engine streaming chunked Python dengan resume jika `aria2c` tidak tersedia.
* **Mendukung Cookie Akun:** Mendukung cookie `ndus` untuk file besar di atas 500MB - puluhan GB.

### 7. Social Media Followers Scraper
* **Instagram Followers & Following:** Mengekstrak seluruh daftar pengikut (*followers*) atau akun yang diikuti (*following*) dari akun target ke format **.TXT** (daftar username bersih) dan **.CSV** (tabel spreadsheet Excel lengkap: User ID, Centang Biru, Nama Lengkap, URL Profil, dll).
* **Auto Session Sync:** Otomatis mendeteksi dan menggunakan sesi login aktif dari folder `Instagram_Downloader/` tanpa perlu login ulang.
* **Proteksi Anti-Banned:** Dilengkapi random sleep jitter dan jeda istirahat berkala untuk keamanan akun.
* **Dukungan Platform Lain:** Struktur direktori modular siap diekspansi untuk platform Twitter/X dan TikTok.

---

## Struktur Direktori

```text
Social_Media_Downloader/
├── Aplikasi_Downloader/                      # Aplikasi gabungan terpisah (Web Browser & Menu Terminal)
│   ├── 1_BUKA_TAMPILAN_WEB.bat               # Buka antarmuka web lokal di browser (localhost:8765)
│   ├── 2_BUKA_MENU_TERMINAL.bat              # Buka menu terminal berwarna untuk semua platform
│   ├── server_tampilan_web.py                # Server HTTP lokal terhubung ke seluruh engine modul
│   ├── tampilan_web.html                     # Halaman antarmuka web (Antrean, Riwayat, Akun & Cookie Web)
│   ├── menu_terminal.py                      # Launcher terminal interaktif untuk 12 modul
│   ├── tema_warna_terminal.py                # Tema Rich UI + helper isolasi path Aplikasi_Downloader
│   ├── Hasil_Download/                       # Semua hasil download dari Aplikasi_Downloader (otomatis)
│   └── Data/                                 # Cookie, sesi, & riwayat khusus Aplikasi_Downloader (otomatis)
├── 1_SETUP_SEKALI_KLIK.bat                   # Setup otomatis library & dependensi sekali klik
│
├── YouTube_Downloader/
│   ├── 1_Unduh_Banyak_Link/                  # Download massal Video, Shorts & Playlist
│   │   ├── BUKA_NOTEPAD_LINK.bat
│   │   ├── BUKA_NOTEPAD_COOKIE.bat
│   │   ├── DOWNLOAD_SEKARANG.bat
│   │   ├── link_youtube.txt
│   │   ├── input_cookie.txt
│   │   └── downloader.py
│   └── 2_Unduh_Channel_dan_Rentang_Waktu/    # Download semua video Channel + Rentang Waktu
│       ├── BUKA_NOTEPAD_TARGET.bat
│       ├── BUKA_NOTEPAD_COOKIE.bat
│       ├── DOWNLOAD_SEKARANG.bat
│       ├── target_channel.txt
│       ├── input_cookie.txt
│       └── channel_downloader.py
│
├── Instagram_Downloader/
│   ├── 1_Filter_Berdasarkan_Keyword/         # Download postingan IG via Filter Kata Kunci
│   │   ├── BUKA_INPUT_TARGET.bat
│   │   ├── JALANKAN_DOWNLOADER.bat
│   │   ├── LOGIN_AKUN.bat
│   │   ├── input_target.txt
│   │   └── ig_filter_downloader.py
│   ├── 2_Unduh_Banyak_Link/                  # Download massal dari daftar link Reels / Post
│   │   ├── BUKA_NOTEPAD_LINK.bat
│   │   ├── DOWNLOAD_SEKARANG.bat
│   │   ├── link_instagram.txt
│   │   └── ig_mass_downloader.py
│   └── 3_Unduh_Semua_Postingan_dan_Rentang_Waktu/ # Download SEMUA postingan profil + Rentang Waktu
│       ├── BUKA_INPUT_TARGET.bat
│       ├── JALANKAN_DOWNLOADER.bat
│       ├── LOGIN_AKUN.bat
│       ├── input_target.txt
│       └── ig_profile_downloader.py
│
├── Twitter_X_Downloader/
│   ├── 1_Unduh_Banyak_Link/                  # Download Foto & Video dari daftar link tweet
│   │   ├── BUKA_NOTEPAD_LINK.bat
│   │   ├── BUKA_NOTEPAD_COOKIE.bat
│   │   ├── DOWNLOAD_SEKARANG.bat
│   │   ├── link_video.txt
│   │   ├── input_cookie.txt
│   │   └── downloader.py
│   └── 2_Unduh_Profil_dan_Rentang_Waktu/     # Download semua media Profil + Rentang Waktu
│       ├── BUKA_NOTEPAD_TARGET.bat
│       ├── BUKA_NOTEPAD_COOKIE.bat
│       ├── DOWNLOAD_SEKARANG.bat
│       ├── target_profil.txt
│       ├── input_cookie.txt
│       └── profile_downloader.py
│
├── TikTok_Downloader/
│   ├── 1_Unduh_Banyak_Link/                  # Download massal Video No-WM & Slide Foto
│   │   ├── BUKA_NOTEPAD_LINK.bat
│   │   ├── BUKA_NOTEPAD_COOKIE.bat
│   │   ├── DOWNLOAD_SEKARANG.bat
│   │   ├── link_tiktok.txt
│   │   ├── input_cookie.txt
│   │   └── downloader.py
│   └── 2_Unduh_Profil_dan_Rentang_Waktu/     # Download semua video Profil + Rentang Waktu
│       ├── BUKA_NOTEPAD_TARGET.bat
│       ├── BUKA_NOTEPAD_COOKIE.bat
│       ├── DOWNLOAD_SEKARANG.bat
│       ├── target_profil.txt
│       ├── input_cookie.txt
│       └── profile_downloader.py
│
├── Universal_Video_Downloader/               # Unduh 1000+ Situs Web/Tube/Dewasa (16 Threads)
│   ├── BUKA_INPUT_LINK.bat
│   ├── BUKA_INPUT_COOKIE.bat
│   ├── UNDUH_VIDEO.bat
│   ├── PETUNJUK_PENGGUNAAN.txt
│   ├── input_links.txt
│   ├── input_cookie.txt
│   └── universal_downloader.py
│
├── TeraBox_Downloader/                       # Unduh TeraBox Master Original Lossless (16 Threads)
│   ├── BUKA_INPUT_LINK.bat
│   ├── BUKA_INPUT_COOKIE.bat
│   ├── UNDUH_TERABOX.bat
│   ├── PETUNJUK_PENGGUNAAN.txt
│   ├── input_links.txt
│   ├── input_cookie.txt
│   └── terabox_downloader.py
│
├── Followers_Scraper/                        # Scraper Followers & Following Media Sosial
│   ├── 1_Instagram_Followers/                # Scraper Followers & Following Instagram
│   │   ├── BUKA_INPUT_TARGET.bat
│   │   ├── BUKA_NOTEPAD_LOGIN.bat
│   │   ├── LOGIN_AKUN.bat
│   │   ├── JALANKAN_SCRAPER.bat
│   │   ├── PETUNJUK_PENGGUNAAN.txt
│   │   ├── input_target.txt
│   │   ├── input_cookie.txt
│   │   ├── ig_follower_scraper.py
│   │   └── Hasil_Scrape/
│   │
│   ├── 2_Instagram_Unfollowers_Tracker/      # Deteksi Unfollower & Yang Tidak Follow Back
│   │   ├── BUKA_NOTEPAD_LOGIN.bat
│   │   ├── LOGIN_AKUN.bat
│   │   ├── CEK_UNFOLLOWERS.bat
│   │   ├── PETUNJUK_PENGGUNAAN.txt
│   │   ├── ig_unfollowers_tracker.py
│   │   └── Hasil_Analisis/
│   │
│   └── README.md
│
├── requirements.txt
└── README.md
```

---

## Instalasi & Persiapan

1. Pastikan **Python 3.10+** sudah terpasang di komputer Anda.
2. Cukup klik 2x file:
   ```text
   1_SETUP_SEKALI_KLIK.bat
   ```
   *File ini akan otomatis mendeteksi Python, memasang seluruh dependensi (`yt-dlp`, `instaloader`, `gallery-dl`, `requests`), serta memeriksa FFmpeg.*
   *(Bahkan jika Anda lupa menjalankan setup, script download di setiap folder sudah dilengkapi fitur auto-install mandiri saat pertama kali dijalankan).*

---

## Cara Penggunaan

### YouTube Downloader
- **Unduh Video, Shorts, & Playlist Satuan/Massal:** Masuk ke folder `YouTube_Downloader/1_Unduh_Banyak_Link/`, buka `BUKA_NOTEPAD_LINK.bat`, tempelkan tautan video, lalu jalankan `DOWNLOAD_SEKARANG.bat`.
- **Unduh Seluruh Channel & Rentang Waktu:** Masuk ke folder `YouTube_Downloader/2_Unduh_Channel_dan_Rentang_Waktu/`, buka `BUKA_NOTEPAD_TARGET.bat`, isi `DARI_TANGGAL` & `SAMPAI_TANGGAL` (opsional) dan tempelkan link channel (`https://www.youtube.com/@NamaChannel`), lalu jalankan `DOWNLOAD_SEKARANG.bat`.

### Instagram Downloader
- **Filter Keyword / Caption:** Masuk ke `Instagram_Downloader/1_Filter_Berdasarkan_Keyword/`, buka `BUKA_INPUT_TARGET.bat`, isi target akun & kata kunci, lalu jalankan `JALANKAN_DOWNLOADER.bat`.
- **Unduh Banyak Link:** Masuk ke `Instagram_Downloader/2_Unduh_Banyak_Link/`, tempel tautan di `BUKA_NOTEPAD_LINK.bat`, lalu jalankan `DOWNLOAD_SEKARANG.bat`.
- **Unduh Semua Postingan & Rentang Waktu:** Masuk ke `Instagram_Downloader/3_Unduh_Semua_Postingan_dan_Rentang_Waktu/`, buka `BUKA_INPUT_TARGET.bat`, tentukan akun target serta rentang tanggal (`DARI_TANGGAL` dan `SAMPAI_TANGGAL`), lalu jalankan `JALANKAN_DOWNLOADER.bat`.

### Twitter / X Downloader
- **Unduh Tweet Satuan / Massal:** Masuk ke `Twitter_X_Downloader/1_Unduh_Banyak_Link/`, tempelkan link tweet di `BUKA_NOTEPAD_LINK.bat`, lalu jalankan `DOWNLOAD_SEKARANG.bat`.
- **Unduh Semua Media Profil & Rentang Waktu:** Masuk ke `Twitter_X_Downloader/2_Unduh_Profil_dan_Rentang_Waktu/`, buka `BUKA_NOTEPAD_TARGET.bat`, tentukan rentang tanggal dan tempel link profil (`https://x.com/username`), lalu jalankan `DOWNLOAD_SEKARANG.bat`.

### TikTok Downloader
- **Unduh Video Bebas Watermark & Slide Foto:** Masuk ke `TikTok_Downloader/1_Unduh_Banyak_Link/`, buka `BUKA_NOTEPAD_LINK.bat`, tempelkan tautan video/slide TikTok, lalu jalankan `DOWNLOAD_SEKARANG.bat`.
- **Unduh Semua Video Profil & Rentang Waktu:** Masuk ke `TikTok_Downloader/2_Unduh_Profil_dan_Rentang_Waktu/`, buka `BUKA_NOTEPAD_TARGET.bat`, tentukan rentang tanggal dan tempel username atau link profil (`https://www.tiktok.com/@username`), lalu jalankan `DOWNLOAD_SEKARANG.bat`.

### Universal Video Downloader (1000+ Situs Tube/Dewasa/Web)
- **Unduh Video Satuan / Massal:** Masuk ke `Universal_Video_Downloader/`, buka `BUKA_INPUT_LINK.bat`, tempelkan tautan video (BoyfriendTV, xHamster, Pornhub, Facebook, Vimeo, dll), lalu jalankan `UNDUH_VIDEO.bat`.
- **Akselerasi & Cookies:** Unduhan menggunakan fragmentasi 16-thread (`-N 16`). Jika situs memerlukan login / verifikasi, tempel cookies di `BUKA_INPUT_COOKIE.bat`.

### TeraBox Master Downloader (16-Thread Accelerated)
- **Unduh Video & File Kualitas Master Asli (Lossless):** Masuk ke `TeraBox_Downloader/`, buka `BUKA_INPUT_LINK.bat`, tempelkan tautan TeraBox (`terabox.com/s/...`, `1024tera.com/s/...`, dll), lalu klik ganda `UNDUH_TERABOX.bat`.
- **File Besar (>500MB) & Akun:** Jika mengunduh file besar atau link private, buka `BUKA_INPUT_COOKIE.bat` dan masukkan cookie `ndus=...` akun TeraBox Anda.

### Followers & Following Scraper
- **Scrape Followers / Following Instagram:** Masuk ke `Followers_Scraper/1_Instagram_Followers/`, buka `BUKA_INPUT_TARGET.bat` untuk mengatur username target (`TARGET_AKUN`), jenis data (`TIPE_DATA=followers`), dan batas data (`MAKSIMAL_DATA=100` atau `0` untuk semua), lalu klik 2x `JALANKAN_SCRAPER.bat`.
  *(Jika baru pertama kali dan belum pernah login di Instagram Downloader, jalankan `LOGIN_AKUN.bat` terlebih dahulu).*
- **Cek Siapa yang Unfollow & Tidak Follback:** Masuk ke `Followers_Scraper/2_Instagram_Unfollowers_Tracker/`, lalu cukup klik 2x `CEK_UNFOLLOWERS.bat`. Script akan langsung menganalisis siapa yang tidak mem-follback Anda serta mendeteksi siapa yang baru saja meng-unfollow Anda sejak pengecekan sebelumnya!



