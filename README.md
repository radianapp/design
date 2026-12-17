# Radian Design — Blueprint Arsitektur & Produk

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

## Executive Summary

**Radian Design** adalah *Local-First Visual Design System Studio*, compiler token, dan validator open source berbasis Python untuk format terbuka `DESIGN.md` (spesifikasi sistem desain untuk AI coding agent yang dipelopori Google Labs / Google Stitch).

Aplikasi ini menyelesaikan dua masalah utama: (1) AI coding agent sering menghasilkan antarmuka yang tidak konsisten (*AI slop*) karena tidak punya acuan visual terstruktur, dan (2) mengedit file `DESIGN.md` secara manual di editor teks bersifat abstrak tanpa bukti visual apakah palet warna, tipografi, dan hierarki komponennya benar-benar nyaman dipakai. Dengan Radian Design, pengguna dapat merancang dari nol (dibantu kalkulator warna OKLCH deterministik), mengimpor `DESIGN.md`/CSS yang ada, atau mengekstrak draf dari screenshot (Pillow + Vision LLM BYOK/Ollama), mengujinya langsung di **Specimen Canvas**, lalu mengekspornya ke kode siap pakai (`theme.css`, `tailwind.theme.json`, Dasa UI, W3C `tokens.json`) dan Google Stitch.

## Architecture Overview

```text
+-------------------------------------------------------------------------+
|                    RADIAN DESIGN (100% Local-First)                     |
+-------------------------------------------------------------------------+
|  Pintu Masuk (v0.1)                                                     |
|   [1] From Scratch + OKLCH Ramp (Python Deterministik)                  |
|   [2] Import DESIGN.md / theme.css / tokens.json (Parser Deterministik) |
|   [3] Image-to-DESIGN.md (Pillow Hex/Area + Vision AI BYOK / Ollama)    |
+-----------------------------------+-------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|  Canonical Core & Quality Gate (Python + Pydantic)                      |
|   - Canonical Design Model (terisolasi dari perubahan spec alpha)       |
|   - Linter & WCAG Contrast Auditor (Light/Dark, AA/AAA)                 |
+-----------------------------------+-------------------------------------+
                                    |
          +-------------------------+-------------------------+
          v                                                   v
+-----------------------------------+   +---------------------------------+
|  Visual Specimen Studio (UI)      |   |  Multi-Stack Exporters (v0.1)   |
|  - Local Studio (127.0.0.1)       |   |  - DESIGN.md (Stitch & Git)     |
|  - 5 Specimen Case Studies        |   |  - theme.css / Dasa UI (oklch)  |
|  - Content Stress-Test Toggles    |   |  - tailwind.theme.json / DTCG   |
+-----------------------------------+   +---------------------------------+
|  Static Web Playground (Browser)  |   |  v0.2 Roadmap                   |
|  - 100% Client-Side HTML/JS       |   |  - Codebase Drift Audit         |
|  - Nol Biaya Server AI            |   |  - Repo Extract & Local MCP     |
+-----------------------------------+   +---------------------------------+
```

## Tech Stack

| Komponen | Pilihan Teknologi | Rujukan Keputusan |
| --- | --- | --- |
| Bahasa & Distribusi | Python 3.11+ (`uv tool install radian-design`) | ADR-01, ADR-02 |
| Core Schema & Parser | `Pydantic v2`, `PyYAML`, `markdown-it-py` | ADR-02, ADR-04 |
| Warna & Ekstraksi Gambar | Kalkulator OKLCH & WCAG (pure Python) + `Pillow` | ADR-02, ADR-03 |
| Vision AI Client (BYOK) | `httpx` ke OpenAI-compatible / Anthropic / Gemini / Ollama lokal | ADR-03 |
| Local Studio UI | `FastAPI` / `Starlette` lokal (`127.0.0.1`) + HTML/CSS/JS ringan (`pywebview` opsional) | ADR-01, ADR-02 |
| Static Web Playground | HTML/CSS/JS statis murni (GitHub Pages / Cloudflare Pages) | ADR-03 |
| Browser Extractor (v0.2) | `Playwright` sebagai ekstra opsional `radian-design[web]` | ADR-05 |

## Phased Roadmap

### Fase v0.1 — Core Local Studio & Static Playground (MVP)
- **Kriteria Selesai:**
  - CLI `radian-design` dapat diinstal via `uv tool install` tanpa Node.js/`npx` (< 15 MB core).
  - Mendukung 3 pintu masuk: From Scratch (OKLCH Ramp), Import (`DESIGN.md`, `theme.css`, `tokens.json`), dan Image-to-`DESIGN.md` (Pillow + BYOK/Ollama).
  - Specimen Canvas lokal dengan 5 studi kasus (Styleguide Sheet, SaaS Dashboard, Auth & Form, Landing Page, E-Commerce) + Content Stress-Test (Overflow, Empty, Error, Light/Dark, Mobile 390px).
  - Linter & WCAG Contrast Auditor berjalan offline.
  - Exporter menghasilkan `DESIGN.md`, `theme.css`, `tailwind.theme.json`, Dasa UI `oklch` CSS, dan W3C `tokens.json`.
  - Static Web Playground aktif di browser tanpa backend AI.

### Fase v0.2 — Retention, Brownfield & Ekosistem Radian
- **Kriteria Selesai:**
  - **Codebase Drift Audit:** Scan proyek lokal terhadap `DESIGN.md` untuk mendeteksi warna/font liar.
  - **Repo Extract:** Ekstrak token dari codebase CSS/Tailwind/HTML yang sudah ada.
  - **Local MCP Server:** Integrasi langsung ke Claude Code, Cursor, Gemini CLI, dan `radian-kit`.
  - **URL Extractor (`[web]` extra):** Ekstraksi *computed CSS* dan screenshot via Playwright opsional.

## Document Map

| # | Berkas | Ringkasan Isi |
| --- | --- | --- |
| 00 | `README.md` | Ringkasan eksekutif, arsitektur, tech stack, roadmap, dan asumsi terbuka |
| 01 | `docs/01-VISION-MISSION.md` | Visi open source, tesis ekosistem, persona, keberlanjutan, dan anti-goals |
| 02 | `docs/02-PRD.md` | Ruang lingkup v0.1/v0.2, Functional & Non-Functional Requirements, edge cases |
| 03 | `docs/03-USER-STORIES.md` | Aktor, epic, user story Given/When/Then, dan matriks keterlacakan FR |
| 04 | `docs/04-ADR.md` | Keputusan arsitektur kunci (ADR-01 s/d ADR-05) beserta trade-off |
| 05 | `docs/05-WIREFRAME.md` | Spesifikasi layar Studio & Playground, 4 state wajib, dan peta endpoint lokal |
| 06 | `docs/06-DATABASE-DESIGN.md` | Desain penyimpanan lokal (config global, cache proyek, state SQLite opsional) |
| 07 | `docs/07-QA-UAT.md` | Piramida tes, matriks test case, data uji dummy, dan release gate |
| 08 | `docs/08-DEPLOYMENT-CICD.md` | Distribusi PyPI/`uv`, deploy Static Playground, CI/CD GitHub Actions, estimasi biaya |
| 09 | `docs/09-LEGAL-COMPLIANCE.md` | Lisensi MIT, privasi API key BYOK, batas hak cipta ekstraksi gambar/URL |
| 10 | `docs/10-WORKFLOW-DIAGRAM.html` | Diagram alur interaktif sistem (deterministik vs AI) |

## Open Questions

| ID | Asumsi / Pertanyaan Terbuka | Cara Verifikasi |
| --- | --- | --- |
| OQ-01 | Asumsi adopsi: format `@google/design.md` stabil atau tetap kompatibel mundur saat naik dari *alpha* ke *v1.0*. | Pantau rilis repositori `google-labs-code/design.md` setiap bulan dan jalankan suite tes adapter. |
| OQ-02 | Asumsi kualitas: kombinasi ekstraksi hex Pillow + prompt terstruktur ke Vision LLM (mis. Gemini / Claude / Qwen-VL lokal) cukup akurat menghasilkan draf `DESIGN.md` tanpa perlu model *fine-tuned*. | Uji 10 screenshot lintas gaya (SaaS, editorial, e-commerce, dark mode) pada tahap MVP dan ukur rasio koreksi manual. |
| OQ-03 | Asumsi ukuran paket: core Python tanpa Playwright tetap di bawah 20 MB sehingga instalasi via `uv tool install` selesai di bawah 10 detik. | Ukur ukuran wheel dan waktu instalasi bersih di CI (Linux/Windows/macOS). |

## Quick Start

```bash
# Instalasi CLI (tanpa Node.js)
uv tool install radian-design

# Buka Local Web Studio (127.0.0.1:8420)
radian-design studio

# Validasi & auto-fix kontras WCAG pada DESIGN.md
radian-design lint DESIGN.md --fix

# Ekspor ke CSS, Tailwind, Dasa UI oklch, atau W3C tokens.json
radian-design export DESIGN.md --target dasa-ui --out-dir ./styles

# Bersihkan riwayat proyek & cache ekstraksi lokal
radian-design cache clear

# Atau gunakan CLI wrapper ringkas di folder scripts/
.\scripts\design studio
.\scripts\design check
```

Untuk panduan lengkap, lihat [docs/USER_GUIDE.md](docs/USER_GUIDE.md), [docs/FAQ.md](docs/FAQ.md), dan [docs/HELP.md](docs/HELP.md).

## Lisensi & Atribusi

- Dirilis di bawah lisensi **MIT** ([LICENSE](LICENSE)).
- Spesifikasi format terbuka `DESIGN.md` mengacu pada `@google/design.md` (Google Labs, Apache-2.0).

## Changelog

- **v0.1.0-dev (2026-12-17):** Implementasi inti v0.1 MVP selesai (CLI, Local Storage, Canonical Model & Multi-Stack Exporters, OKLCH Ramp & WCAG Auditor, Image-to-`DESIGN.md` Pillow + BYOK/Ollama, Local Web Studio, Specimen Canvas 5 Studi Kasus, Static Web Playground, CI/CD & Docs).
- **v1.0 (2026-12-15):** Blueprint awal disusun dan divalidasi melalui Discovery, Stress-Test (`layak-dengan-syarat`), dan Diagram Alur Interaktif.
