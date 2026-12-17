# Catatan Perubahan

Susunan: Bab (`## Versi M.x (Major)`) > Sub-bab (`### M.m.x (Minor)`) > judul
(`#### M.m.p — judul (tanggal)`). Versi terbaru di atas.

Setiap commit yang mengubah perilaku, antarmuka, atau dokumentasi menambahkan satu butir
pada bagian **Belum Dirilis** di commit yang sama; saat rilis butir itu dipindahkan ke judul
versi barunya.

## Belum Dirilis

- CLI wrapper `design` di folder `scripts/` (`design.ps1`, `design.cmd`, `design`, `dev-local.{ps1,sh}`, `scripts/README.md`) untuk memanggil `design studio`, `design lint`, `design export`, dan `design check`.
- CI/CD GitHub Actions (`ci.yml` matrix OS + cek wheel `< 15 MB`, `release.yml` PyPI Trusted Publishing & GitHub Pages), `LICENSE` (MIT), `SECURITY.md`, serta `docs/USER_GUIDE.md`, `docs/FAQ.md`, `docs/HELP.md`, dan `README.md` Quick Start (`W-008`).
- Static Web Playground (`playground/`) 100% client-side HTML/CSS/JS dengan 3 preset, kalkulator WCAG JS, Specimen Canvas, validasi hex inline, banner `uv tool install radian-design`, serta *Copy CSS* & *Download DESIGN.md* (`W-007`).
- Specimen Canvas 5 studi kasus lengkap (*Token Sheet*, *SaaS Dashboard*, *Auth & Form*, *Landing Page*, *E-Commerce*), *Content Stress-Test* (*Normal*, *Long Overflow*, *Empty State*, *Error State*), serta viewport `1440px`/`390px` anti-overflow (`W-006`).
- Local Web Studio (`127.0.0.1`) berbasis FastAPI + UI `SCR-01` Start Hub (termasuk galeri 5 preset visual), `SCR-02` Editor 2-Way Live Sync & *Auto-Fix Lightness*, `SCR-03` Export & Sync Modal, serta CLI `radian-design studio` & `export` (`W-005`).
- Referensi wireframe UI/UX & Design System via MCP Stitch (`SCR-01`–`SCR-04`) disimpan di `docs/stitch/` sebagai kontrak visual untuk `W-005`–`W-007` (`W-009`).
- Image-to-`DESIGN.md` hybrid pipeline: ekstraktor palet Pillow + cache SHA-256 (`extraction_cache` TTL 30 hari) + klien Vision AI BYOK/Ollama (`httpx`) dengan fallback WCAG (`W-004`).
- Kalkulator OKLCH Ramp Generator (16 token Light & Dark deterministik), Schema Linter & WCAG 2.1 Contrast Auditor, *Auto-Fix Lightness*, serta subcommand `radian-design lint [--fix]` (`W-003`).
- Canonical Design Model (`CanonicalDesignSystem`), `StitchAlphaAdapter` (`DESIGN.md`), importer/exporter `theme.css` & W3C `tokens.json`, serta exporter `tailwind.theme.json` & Dasa UI `oklch()` (`W-002`).
- Bootstrap proyek Python `radian-design` (`pyproject.toml`, `uv`, `ruff`, `pytest`), CLI dasar (`--version`, `--help`, `cache clear`, stub `studio`/`lint`/`export`), serta penyimpanan lokal `config.toml` dan SQLite `state.db` (`W-001`).
