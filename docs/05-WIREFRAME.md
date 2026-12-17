# 05 — Wireframe & Interaction Specification

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

## Screens

### SCR-01 — Start / Import Hub
- **Tujuan:** Memilih cara memulai proyek `DESIGN.md` baru atau membuka proyek lokal terakhir.
- **Elemen Kunci:** 3 kartu pintu masuk (*New from Scratch + OKLCH*, *Import DESIGN.md / CSS*, *Extract from Image*), daftar *Recent Projects*, dan tombol *Settings (BYOK / Ollama)*.
- **Empat State Wajib:**
  - *Empty:* Belum ada proyek terbaru; menampilkan 3 kartu aksi utama dan 2 preset contoh siap klik.
  - *Loading:* Indikator progres deterministik saat mem-parse file atau memanggil Pillow + Vision AI.
  - *Error:* Banner inline berisi alasan spesifik (mis. format YAML rusak di baris ke-X, atau API key BYOK gagal) dengan tombol *Edit Manual* atau *Ulangi*.
  - *Success:* Otomatis masuk ke `SCR-02` (Studio Workspace) dengan proyek aktif.

### SCR-02 — Studio Workspace (Editor + Specimen Canvas)
- **Tujuan:** Mengedit token/Markdown dan langsung melihat dampaknya pada UI nyata.
- **Elemen Kunci:**
  - **Topbar:** Nama proyek, indikator Linter & WCAG (mis. `0 Error • 1 Warning`), tombol *Export*, dan toggle *Light/Dark*.
  - **Panel Kiri (Editor):** Tab *Visual Tokens* (color picker, OKLCH Ramp, tipografi, radius/spacing) dan tab *Markdown / YAML* (2-way live sync).
  - **Panel Kanan (Specimen Canvas):** Tab 5 studi kasus (*Token Sheet*, *SaaS Dashboard*, *Auth & Form*, *Landing Page*, *E-Commerce*), toggle *Content Stress-Test* (*Normal*, *Long Overflow*, *Empty State*, *Error State*), dan toggle *Viewport* (*1440px* vs *390px*).
- **Empat State Wajib:**
  - *Empty:* Bila section `Components` atau `Do's & Don'ts` kosong, Canvas tetap merender token warna/font default dengan badge pengingat di Linter.
  - *Loading:* Skeleton singkat (< 100 ms) saat beralih antar studi kasus pertama kali.
  - *Error:* Peringatan inline di samping token yang melanggar format atau rasio kontras WCAG < 4.5:1, lengkap dengan tombol *Auto-Fix Lightness*.
  - *Success:* Pembaruan CSS Variables di Canvas terjadi instan (< 100 ms) dengan status tersimpan lokal.

### SCR-03 — Export & Sync Modal
- **Tujuan:** Memilih format output kode dan menulis `DESIGN.md` ke proyek Git atau menyalin untuk Google Stitch.
- **Elemen Kunci:** Checkbox target ekspor (`DESIGN.md`, `theme.css`, `tailwind.theme.json`, `dasa-ui-tokens.css`, `tokens.json`), pratinjau diff/kode, pemilih direktori tujuan, dan tombol *Copy for Google Stitch*.
- **Empat State Wajib:**
  - *Empty:* Jika belum ada target dipilih, tombol *Export* nonaktif dengan petunjuk memilih minimal 1 format.
  - *Loading:* Spinner singkat saat menulis berkas ke disk lokal.
  - *Error:* Peringatan jika path tujuan tidak memiliki izin tulis atau terdapat error Linter kritis (opsi *Export Anyway* tersedia dengan konfirmasi).
  - *Success:* Daftar berkas yang berhasil dibuat/diperbarui beserta ringkasan ukuran file.

### SCR-04 — Static Web Playground (Browser Publik)
- **Tujuan:** Memberikan demo interaktif tanpa instalasi dan tanpa biaya server AI.
- **Elemen Kunci:** Preset selector, editor token ringkas, Specimen Canvas penuh, tombol *Download DESIGN.md / Copy CSS*, dan banner ajakan instalasi CLI lokal untuk fitur *Image-to-DESIGN.md*.
- **Empat State Wajib:** *Empty* (memuat preset default otomatis), *Loading* (memuat aset statis), *Error* (validasi hex/kontras di browser), *Success* (unduh/salin file langsung di sisi klien).

## Navigation & Responsive Behavior

- **Desktop (>= 1024px):** Split-pane horizontal pada `SCR-02` (Editor 380–440px di kiri, Specimen Canvas fleksibel di kanan).
- **Mobile / Layar Sempit (< 1024px):** Tab switcher di atas layar untuk berganti antara *Editor* dan *Canvas* agar area kerja tidak terjepit.

## Interaction and Endpoint Map (Local Studio `127.0.0.1`)

| Aksi UI | Endpoint Lokal | Sifat | Keluaran |
| --- | --- | --- | --- |
| Muat / buat proyek | `POST /api/projects/open` | Deterministik | Canonical Model JSON + Linter report |
| Hitung OKLCH Ramp | `POST /api/tokens/oklch-ramp` | Deterministik | 12–16 token Light/Dark + skor WCAG |
| Ekstrak dari Gambar | `POST /api/extract/image` | Hybrid (Pillow + BYOK AI) | Draf Canonical Model + hex palette |
| Update token / Markdown | `PUT /api/projects/current` | Deterministik | Compiled CSS Variables + Linter report |
| Ekspor berkas ke disk | `POST /api/export` | Deterministik | Daftar path file yang ditulis |
