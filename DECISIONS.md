# Decision Log — Radian Design

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

| ID | Tanggal | Keputusan | Alasan | Menggantikan | Dokumen Terdampak |
| --- | --- | --- | --- | --- | --- |
| D-01 | 2026-12-15 | Produk terpisah: **Radian Design** (100% Open Source, lisensi MIT), *composable* dengan `radian-skills`, `radian-kit`, dan `Dasa UI`. | Audiens desainer UI/UX & frontend dev serta kebutuhan UI visual berbeda dari `radian-skills` yang fokus pada CLI/SOP teks. | - | README, 01, 02, 04, 09 |
| D-02 | 2026-12-15 | 100% Python-based (`uv tool install radian-design`), tanpa kewajiban Node.js/`npx`. Bridge ke `@google/design.md` hanya opsional. | Konsisten dengan ekosistem Radian, ringan (<15 MB core), deterministik di parsing, OKLCH math, dan linting. | - | README, 02, 04, 08 |
| D-03 | 2026-12-15 | Arsitektur Local-First + BYOK/Ollama untuk fitur AI, ditambah **Static Web Playground** publik tanpa backend AI. | Biaya server Rp0 untuk maintainer, privasi API key user terjaga, sekaligus punya demo interaktif publik di browser. | - | README, 01, 04, 08, 09 |
| D-04 | 2026-12-15 | Pemisahan **Canonical Design Model** (Pydantic) dari **Spec/Stack Adapters** (`StitchAlphaAdapter`, `TailwindAdapter`, `DasaUIAdapter`, `CSSAdapter`). | Spesifikasi `@google/design.md` masih berstatus *alpha*; adapter melindungi core dari perubahan skema upstream. | - | README, 02, 04, 06 |
| D-05 | 2026-12-15 | Pemangkasan cakupan bertahap: **v0.1** (Studio, OKLCH Ramp, Import, Image BYOK, Specimen Canvas, Linter, Exporter, Static Playground) dan **v0.2** (Codebase Drift Audit, Repo Extract, Local MCP, URL Extractor `[web]`). | Mencegah *maintainer burnout* pada proyek solo open source dan mempercepat *dogfooding* v0.1. | - | README, 02, 03, 04, 08 |
| D-06 | 2026-12-15 | Verdict Stress-Test: **`layak-dengan-syarat`** (nol biaya server LLM + pemangkasan v0.1/v0.2). | Menjaga proyek tetap ramping, lokal, dan menyenangkan untuk dirawat sendiri tanpa tekanan monetisasi. | - | README, 01, 08 |
