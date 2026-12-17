# 02 — Product Requirements Document (PRD)

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

## Scope

### In-Scope (v0.1 — MVP Open Source)
- CLI Python (`radian-design`) dan **Local Web Studio** (`127.0.0.1`, opsional `pywebview`).
- **3 Pintu Masuk:** From Scratch (+ OKLCH Ramp Generator), Import (`DESIGN.md`, `theme.css`, `tokens.json`), dan Image-to-`DESIGN.md` (Pillow + Vision AI BYOK/Ollama).
- **Canonical Design Model** + Adapter `@google/design.md` (alpha).
- **Linter & WCAG Auditor** offline.
- **Specimen Canvas** dengan 5 studi kasus + Content Stress-Test Toggles + 2-Way Live Sync.
- **Multi-Stack Exporters:** `DESIGN.md`, `theme.css`, `tailwind.theme.json`, Dasa UI `oklch` CSS, W3C `tokens.json`.
- **Static Web Playground** (HTML/JS client-side murni tanpa backend).

### Out-of-Scope (Ditunda ke v0.2 sesuai D-05)
- Codebase Drift Audit (`radian-design audit`).
- Reverse-Extract dari repository kode existing.
- Local MCP Server (`radian-design mcp`).
- Website URL Extractor berbasis Playwright (`radian-design[web]`).
- Cloud Team Sync, akun pengguna, dan sistem pembayaran.

## Functional Requirements

| ID | Fitur | Deskripsi Singkat | Prioritas |
| --- | --- | --- | --- |
| **FR-01** | CLI & Local Studio Launcher | Pengguna dapat menjalankan `radian-design studio` untuk membuka antarmuka visual lokal di browser atau jendela desktop ringan. | Must |
| **FR-02** | From Scratch & OKLCH Ramp Generator | Dari 1 warna primer dan 1 warna netral, sistem menghitung 12–16 token warna semantik (Light & Dark Mode) secara deterministik di ruang warna OKLCH beserta skor kontras WCAG. | Must |
| **FR-03** | Import `DESIGN.md` & Token Kode | Pengguna dapat mengimpor file `DESIGN.md` (termasuk ekspor Google Stitch/Foldline), `theme.css`, atau W3C `tokens.json` ke dalam Canonical Model. | Must |
| **FR-04** | Image-to-`DESIGN.md` (Hybrid) | Pengguna mengunggah gambar/screenshot; Pillow mengekstrak palet hex & persentase area secara deterministik, lalu Vision AI (BYOK/Ollama) melengkapi tipografi, atmosfer, dan *Do's & Don'ts*. | Must |
| **FR-05** | Linter & WCAG Contrast Auditor | Memeriksa validitas skema `DESIGN.md`, format warna, kelengkapan section wajib, dan menandai pasangan teks-latar dengan rasio kontras di bawah 4.5:1 (AA). | Must |
| **FR-06** | Specimen Canvas (5 Studi Kasus) | Menampilkan preview komponen nyata terikat CSS Variables live untuk: Token Sheet, SaaS Dashboard, Auth & Form, Landing Page, dan E-Commerce. | Must |
| **FR-07** | Content Stress-Test & Viewport Toggle | Pengguna dapat menguji Teks Overflow, Empty State, Validation Error, Light/Dark Mode, dan ukuran layar Desktop (1440px) vs Mobile (390px) di Canvas. | Should |
| **FR-08** | 2-Way Live Sync Editor | Perubahan token di form visual atau di editor teks Markdown langsung memperbarui Specimen Canvas secara *real-time* tanpa reload penuh. | Should |
| **FR-09** | Multi-Stack Exporter & Stitch/Git Sync | Mengekspor Canonical Model ke `DESIGN.md` valid (siap import Google Stitch / simpan ke root Git), `theme.css`, `tailwind.theme.json`, Dasa UI `oklch`, dan W3C `tokens.json`. | Must |
| **FR-10** | Static Web Playground | Versi HTML/CSS/JS statis yang dapat dijalankan di browser publik untuk mencoba preset, edit token, Specimen Canvas, dan ekspor CSS/Tailwind tanpa instalasi atau server AI. | Should |

## Non-functional Requirements

| Kategori | Target Terukur | Asal / Rasional |
| --- | --- | --- |
| **Ukuran & Instalasi** | Ukuran paket core wheel < 15 MB; instalasi via `uv tool install` < 15 detik pada koneksi standar. | D-02 & D-05: tanpa Playwright/Node.js agar adopsi cepat. |
| **Latensi Deterministik** | Kompilasi OKLCH, Linter, dan pembaruan Specimen Canvas < 100 ms di mesin lokal. | Pengalaman *live editing* terasa instan. |
| **Keamanan Rahasia** | API key BYOK hanya disimpan di `~/.config/radian-design/` atau env var; 0 rahasia ditulis ke repo proyek. | D-03 & pencegahan kebocoran Git. |
| **Portabilitas** | Berjalan di Linux, macOS, dan Windows (Python 3.11+). | Target developer lintas OS. |
| **Ketersediaan Offline** | Seluruh fitur kecuali Image-to-`DESIGN.md` cloud BYOK berjalan 100% offline. | Prinsip Local-First. |

## Edge Cases

1. **Gambar sangat monokrom atau buram saat Image-to-`DESIGN.md`:** Pillow menghasilkan sedikit warna; sistem tetap menyusun warna netral/kontras fallback yang lolos WCAG dan memberi peringatan ke pengguna agar memeriksa ulang palet.
2. **Import `DESIGN.md` dengan format tidak standar atau parsial:** Parser melakukan *best-effort mapping*, menandai bagian yang tidak terbaca sebagai *warnings* di panel Linter tanpa membuat aplikasi crash.
3. **API Key BYOK tidak valid, kuota habis, atau Ollama mati:** Aplikasi menampilkan pesan error yang jelas dan tetap mempertahankan hasil ekstraksi Pillow deterministik agar pengguna tidak kehilangan progres.
4. **Kontras warna pilihan user gagal WCAG AA:** Linter memberi penanda visual kuning/merah di Specimen Canvas dan menawarkan 1-klik *Auto-Adjust Lightness* di OKLCH agar lolos kontras 4.5:1.
