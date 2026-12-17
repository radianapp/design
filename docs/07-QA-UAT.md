# 07 — QA and UAT Plan

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

## Test Pyramid

- **Unit Tests (70% — `pytest`):** Kalkulator OKLCH, perhitungan kontras WCAG, parser YAML/Markdown, Canonical Model validation, dan seluruh Multi-Stack Exporters. Berjalan 100% offline dan deterministik.
- **Integration Tests (20% — `pytest` + `httpx.AsyncClient`):** Endpoint API Local Studio (`/api/tokens/oklch-ramp`, `/api/export`, `/api/extract/image` dengan mock response Vision LLM dan gambar uji Pillow).
- **UI & Cross-Viewport Smoke Tests (10%):** Verifikasi Specimen Canvas dan Static Web Playground pada lebar 390px dan 1440px, mode Light/Dark, serta uji `uv tool install` bersih di CI.

## Test Case Matrix

| Case ID | Story | Skenario Uji | Tipe | Hasil Diharapkan |
| --- | --- | --- | --- | --- |
| **TC-01** | US-01 | Jalankan `radian-design studio` di environment Python bersih tanpa Node.js. | Fungsional | Server `127.0.0.1` aktif < 3 detik; exit code normal saat ditutup. |
| **TC-02** | US-02 | Input warna primer `#086AD8` dan netral `#64748B` ke OKLCH Ramp Generator. | Fungsional | Menghasilkan >= 12 token Light & Dark Mode; seluruh pasangan teks utama lolos WCAG >= 4.5:1. |
| **TC-03** | US-03 | Impor contoh `DESIGN.md` ekspor Google Stitch dan file `DESIGN.md` dengan YAML rusak. | Fungsional & Negatif | File valid termuat penuh; file rusak memunculkan pesan error baris yang jelas tanpa crash. |
| **TC-04** | US-04 | Ekstrak gambar UI dummy dengan mock Vision LLM sukses, dan uji saat API key invalid / Ollama mati. | Fungsional & Negatif | Saat sukses, hex dari Pillow tetap terjaga; saat AI gagal, error tampil jelas dan palet Pillow tetap bisa dipakai. |
| **TC-05** | US-05 | Uji pasangan warna kontras rendah (`#94A3B8` di atas `#FFFFFF`) lalu klik *Auto-Fix Lightness*. | Fungsional | Linter menandai gagal AA; setelah auto-fix, rasio kontras >= 4.5:1. |
| **TC-06** | US-06 | Beralih antar 5 studi kasus di Specimen Canvas. | Fungsional | Semua studi kasus merender token aktif tanpa error konsol JS. |
| **TC-07** | US-07 | Aktifkan *Long Text Overflow* + *Mobile 390px* + *Dark Mode*. | UI / Responsif | Tidak ada elemen terpotong horizontal (*horizontal overflow*) pada kartu dan form uji. |
| **TC-08** | US-08 | Ubah `radius.md` di editor teks Markdown dan cek pembaruan Canvas. | Fungsional | CSS variable di Canvas berubah dalam < 100 ms. |
| **TC-09** | US-09 | Ekspor ke folder repo dummy yang memiliki `config.toml` di `~/.config/radian-design/`. | Keamanan & Fungsional | File `DESIGN.md`, `theme.css`, `tailwind.theme.json`, `tokens.json` tercipta valid; nol kredensial tertulis ke repo. |
| **TC-10** | US-10 | Buka Static Web Playground offline (tanpa server Python) dan ekspor CSS. | Fungsional | Canvas bekerja penuh di browser dan file CSS/MD dapat diunduh. |

## Test Data

- Gunakan data dummy sintetis: palet brand fiktif ("Nusantara Tech", `#086AD8`), screenshot wireframe sintetis yang dibuat lewat Pillow saat test suite berjalan, dan contoh `DESIGN.md` berlisensi terbuka. Jangan gunakan kredensial asli atau screenshot aplikasi berhak cipta di repositori test.

## Release Gate (Kriteria Rilis v0.1)

1. Seluruh `pytest` (unit + integration) lulus 100% di Linux, macOS, dan Windows (GitHub Actions matrix).
2. Coverage modul core (`oklch`, `parser`, `linter`, `exporters`) >= 85%.
3. Ukuran paket wheel `.whl` < 15 MB dan uji `uv tool install` bersih berhasil tanpa `npx`/Node.js.
4. Tidak ada temuan rahasia atau path absolut lokal di paket distribusi.
