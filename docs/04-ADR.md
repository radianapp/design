# 04 — Architecture Decision Records (ADR)

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

## ADR-01 — Repositori Terpisah `Radian Design` vs Modul `radian-skills` (Merujuk D-01)
- **Status:** Accepted
- **Context:** `radian-skills` mengelola koleksi `SKILL.md` berbasis CLI/teks, sedangkan pengelola `DESIGN.md` membutuhkan antarmuka visual (*Specimen Canvas*, color picker OKLCH, dropzone gambar) serta menyasar audiens desainer UI/UX yang tidak selalu memakai CLI agent skills.
- **Options:**
  1. **Digabung menjadi subcommand di `radian-skills`:** Instalasi tunggal, tetapi membebani `radian-skills` dengan dependensi UI/gambar dan mengaburkan positioning.
  2. **Dipisah sebagai `radian-design` dengan kontrak integrasi:** Repo mandiri yang ringan, tetap dapat dipanggil oleh `radian-kit` atau diekspor ke proyek yang memakai `radian-skills`.
- **Decision:** Memilih **Opsi 2 (Repositori & Produk Terpisah)**.
- **Consequences / Trade-offs:** Perlu merawat satu repositori terpisah (CI, rilis PyPI), namun arsitektur dan UX visual dapat dioptimalkan tanpa kompromi.

## ADR-02 — Pure Python Core Tanpa Kewajiban Node.js / `npx` (Merujuk D-02)
- **Status:** Accepted
- **Context:** Tooling resmi `@google/design.md` saat ini didistribusikan via `npx` (Node.js). Ekosistem Radian berjalan di Python 3.11+ (`uv`).
- **Options:**
  1. **Wrapper Node.js / Bun:** Memaksa pengguna Python menginstal Node.js runtime hanya untuk memvalidasi Markdown/YAML.
  2. **100% Python Core (`PyYAML`, `Pydantic`, `markdown-it-py`, `Pillow`, kalkulator OKLCH pure Python):** Berjalan langsung di Python dengan opsi flag `--verify-upstream` bila user kebetulan memiliki `npx`.
- **Decision:** Memilih **Opsi 2 (100% Python Core)**.
- **Consequences / Trade-offs:** Harus menjaga paritas aturan linter terhadap spesifikasi Google Labs melalui *adapter test suite*, tetapi pengalaman instalasi via `uv tool install radian-design` jauh lebih cepat dan seragam.

## ADR-03 — Local-First BYOK/Ollama + Static Web Playground (Merujuk D-03)
- **Status:** Accepted
- **Context:** Fitur *Image-to-DESIGN.md* membutuhkan Vision LLM. Menjalankan backend hosted AI menimbulkan biaya API, kebutuhan autentikasi, dan risiko penyalahgunaan sejak hari pertama.
- **Options:**
  1. **Hosted SaaS Backend AI:** Memudahkan user mencoba AI di web, tetapi membebani maintainer biaya server/API dan kompleksitas billing.
  2. **Local-First BYOK/Ollama + Static Web Playground:** Proses AI berjalan dari mesin user memakai API key pribadi atau Ollama lokal; demo publik di web murni statis (HTML/JS client-side).
- **Decision:** Memilih **Opsi 2 (Local-First BYOK/Ollama + Static Web Playground)**.
- **Consequences / Trade-offs:** Pengunjung web statis belum bisa mencoba *Image-to-DESIGN.md* AI langsung di browser (diarahkan menginstal CLI lokal), namun biaya operasional maintainer menjadi Rp0 dan privasi API key terjaga.

## ADR-04 — Canonical Design Model Terpisah dari Spec/Stack Adapters (Merujuk D-04)
- **Status:** Accepted
- **Context:** Format `@google/design.md` masih berstatus *alpha* dan berpotensi mengalami perubahan struktur YAML atau penamaan section.
- **Options:**
  1. **Mengikat struktur UI dan exporter langsung ke YAML mentah Google Stitch:** Sederhana di awal, rapuh bila upstream berubah.
  2. **Canonical Design Model (Pydantic) + Adapter Layer:** UI Studio, OKLCH Generator, dan WCAG Auditor hanya berinteraksi dengan model internal; konversi ke Stitch, Tailwind, Dasa UI, atau W3C DTCG ditangani oleh adapter terpisah.
- **Decision:** Memilih **Opsi 2 (Canonical Model + Adapter Layer)**.
- **Consequences / Trade-offs:** Menambah satu lapisan mapping di kode, tetapi melindungi seluruh fitur inti dari *breaking changes* eksternal.

## ADR-05 — Pemangkasan Cakupan v0.1 vs v0.2 (Merujuk D-05)
- **Status:** Accepted
- **Context:** Maintainer tunggal berisiko mengalami *burnout* jika memaksakan Playwright browser scraper, Codebase Drift Audit, Repo Extract, dan MCP Server di rilis perdana.
- **Options:**
  1. **Rilis semua fitur sekaligus (v1.0 penuh):** Waktu rilis lama dan ukuran paket membengkak (~200 MB karena Playwright).
  2. **Rilis bertahap v0.1 (Core Studio, OKLCH, Image BYOK, Canvas, Exporter, Static Playground) → v0.2 (Drift Audit, Repo Extract, Local MCP, URL Extractor `[web]`):** Core tetap < 15 MB dan cepat dipakai *dogfooding*.
- **Decision:** Memilih **Opsi 2 (Phased Scope v0.1 → v0.2)**.
- **Consequences / Trade-offs:** Fitur retensi jangka panjang (*Drift Audit*) baru hadir di v0.2, sehingga v0.1 harus benar-benar unggul pada kualitas *Specimen Canvas* dan *OKLCH Ramp*.
