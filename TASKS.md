# TASKS.md — Radian Design (v0.1 MVP)

> Daftar fitur dan tiket implementasi v0.1 merujuk pada `README.md`, `DECISIONS.md`, dan `docs/01`–`09`.
> Setiap item induk `- [ ] **...**` merepresentasikan satu fitur utuh (satu tiket RAKIT), dengan sub-tugas rinci bersarang di bawahnya.

---

- [x] **Bootstrap Proyek Python, CLI Dasar & Local Storage**
  - **Rujukan:** `FR-01`, `US-01`, `ADR-02`, `docs/06-DATABASE-DESIGN.md`, `docs/08-DEPLOYMENT-CICD.md`
  - **Acceptance Criteria (Given/When/Then):**
    - **Given** repositori bersih tanpa Node.js/`npx`, **When** proyek diinstal via `uv sync` atau `uv tool install .` dan menjalankan `radian-design --help` serta `radian-design cache clear`, **Then** CLI berjalan normal, `config.toml` (`~/.config/radian-design/`) dan SQLite `state.db` (`~/.local/share/radian-design/, tabel recent_projects & extraction_cache`) terinisialisasi idempoten dengan `PRAGMA user_version`, dan `pytest` + `ruff` lulus.
  - **Pagar:**
    - `allowed_paths`: `pyproject.toml`, `src/radian_design/**`, `tests/**`, `rakit.yaml`, `README.md`
    - `forbidden_paths`: `.env*`, `*.pem`, `*.key`, `secrets/`, `.rakit/`
  - **To-do:**
    - [x] Siapkan `pyproject.toml` (Python 3.11+, `pydantic>=2`, `pyyaml`, `markdown-it-py`, `pillow`, `httpx`, `fastapi`, `uvicorn`, `typer` atau `argparse`), konfigurasi `ruff` & `pytest`, serta perbarui `rakit.yaml` (`lint_command`, `test_command`).
    - [x] Buat struktur paket `src/radian_design/` (`cli.py`, `storage/config.py`, `storage/state_db.py`) dan entry point CLI `radian-design` (`studio`, `lint`, `export`, `cache clear`).
    - [x] Implementasikan pengelolaan `config.toml` global (BYOK provider, model, Ollama URL, izin file `0600`) dan SQLite `state.db` (`recent_projects`, `extraction_cache`, migrasi `PRAGMA user_version`).
    - [x] Tulis unit test (`pytest`) untuk CLI, inisialisasi/migrasi `state.db`, dan isolasi `config.toml` (nol rahasia ke folder proyek).

- [x] **Canonical Design Model, Parser & Multi-Stack Exporters**
  - **Rujukan:** `FR-03`, `FR-09`, `US-03`, `US-09`, `ADR-04`, `TC-03`, `TC-09`
  - **Acceptance Criteria (Given/When/Then):**
    - **Given** file `DESIGN.md` (valid maupun parsial/YAML rusak), `theme.css`, atau W3C `tokens.json`, **When** diimpor ke Canonical Design Model lalu diekspor ke target `DESIGN.md`, `theme.css`, `tailwind.theme.json`, Dasa UI `oklch`, dan W3C `tokens.json`, **Then** file valid terkonversi akurat tanpa kehilangan token, file rusak menghasilkan warning/error baris yang jelas tanpa crash, dan nol kredensial tertulis ke disk proyek.
  - **Pagar:**
    - `allowed_paths`: `src/radian_design/core/**`, `src/radian_design/adapters/**`, `tests/**`
    - `forbidden_paths`: `.env*`, `*.pem`, `*.key`, `secrets/`, `.rakit/`
  - **To-do:**
    - [x] Definisikan `CanonicalDesignSystem` (Pydantic v2) untuk warna semantik Light/Dark, tipografi, spacing, radius, elevasi, metadata atmosfer, komponen, dan *Do's & Don'ts*.
    - [x] Implementasikan parser/importer untuk `DESIGN.md` (`StitchAlphaAdapter` best-effort + line error reporting), `theme.css` (CSS custom properties), dan W3C `tokens.json` (DTCG).
    - [x] Implementasikan exporter multi-stack: `DESIGN.md` (siap Stitch & Git), `theme.css`, `tailwind.theme.json`, `dasa-ui-tokens.css` (`oklch()`), dan `tokens.json` (W3C DTCG).
    - [x] Tulis unit test komprehensif (`pytest`) untuk round-trip import/export, edge case YAML rusak/parsial, dan keamanan path tulis.

- [x] **Kalkulator OKLCH Ramp, Linter & WCAG Contrast Auditor**
  - **Rujukan:** `FR-02`, `FR-05`, `US-02`, `US-05`, `TC-02`, `TC-05`
  - **Acceptance Criteria (Given/When/Then):**
    - **Given** 1 warna primer (mis. `#086AD8`) dan 1 warna netral (mis. `#64748B`), **When** OKLCH Ramp Generator dan Linter/WCAG Auditor dijalankan (atau `radian-design lint`), **Then** sistem menghasilkan >= 12 token semantik Light & Dark Mode secara deterministik (< 100 ms), menandai pasangan kontras < 4.5:1 (AA), dan tombol/fungsi *Auto-Fix Lightness* memperbaiki pasangan tersebut hingga >= 4.5:1.
  - **Pagar:**
    - `allowed_paths`: `src/radian_design/oklch/**`, `src/radian_design/linter/**`, `src/radian_design/cli.py`, `tests/**`
    - `forbidden_paths`: `.env*`, `*.pem`, `*.key`, `secrets/`, `.rakit/`
  - **To-do:**
    - [x] Implementasikan konversi sRGB <-> Linear RGB <-> OKLab/OKLCH pure Python yang deterministik dan perhitungan rasio kontras WCAG 2.1.
    - [x] Implementasikan OKLCH Ramp Generator untuk menghasilkan minimal 12–16 token semantik Light & Dark Mode (`primary`, `on-primary`, `surface`, `on-surface`, `border`, status, dll.) dari 1 warna primer + 1 netral.
    - [x] Implementasikan Schema Linter & WCAG Auditor (validasi section wajib `DESIGN.md`, format warna, kontras AA 4.5:1 / AAA) beserta fungsi *Auto-Fix Lightness*.
    - [x] Integrasikan subcommand `radian-design lint` dan tulis unit test (`pytest`) untuk akurasi matematika OKLCH, kontras WCAG, dan auto-fix.

- [x] **Image-to-DESIGN.md Hybrid Pipeline (Pillow + Vision AI BYOK/Ollama)**
  - **Rujukan:** `FR-04`, `US-04`, `ADR-03`, `TC-04`, `docs/09-LEGAL-COMPLIANCE.md`
  - **Acceptance Criteria (Given/When/Then):**
    - **Given** gambar/screenshot UI dan konfigurasi BYOK (OpenAI/Anthropic/Gemini) atau Ollama lokal, **When** ekstraksi dijalankan, **Then** Pillow mengekstrak palet hex dominan & persentase area terlebih dahulu (tersimpan di `extraction_cache` TTL 30 hari tanpa menyimpan gambar asli), Vision AI melengkapi draf `DESIGN.md` dengan menjaga hex Pillow, dan jika AI gagal/offline maka error tampil jelas sambil tetap mempertahankan palet Pillow fallback yang lolos WCAG.
  - **Pagar:**
    - `allowed_paths`: `src/radian_design/extractor/**`, `tests/**`
    - `forbidden_paths`: `.env*`, `*.pem`, `*.key`, `secrets/`, `.rakit/`
  - **To-do:**
    - [x] Implementasikan ekstraktor deterministik Pillow: kuantisasi warna dominan, persentase area, klasifikasi warna netral/aksen, dan fallback kontras WCAG untuk gambar monokrom/buram.
    - [x] Integrasikan hash SHA-256 ke `extraction_cache` SQLite (hanya simpan array hex, hapus file sementara setelah proses, TTL 30 hari).
    - [x] Implementasikan klien `httpx` Vision AI BYOK (OpenAI-compatible, Anthropic, Gemini) & Ollama lokal dengan prompt terstruktur dan validasi output ke Canonical Model.
    - [x] Tulis integration & unit test (`pytest` + mock `httpx` + gambar sintetis Pillow) untuk skenario sukses, gambar monokrom, API key invalid, dan Ollama mati.

- [x] **Local Web Studio Shell, Start Hub, Editor 2-Way Sync & Export Modal**
  - **Rujukan:** `FR-01`, `FR-08`, `FR-09`, `US-01`, `US-08`, `US-09`, `SCR-01`, `SCR-02`, `SCR-03`, `TC-01`, `TC-08`, `TC-09`
  - **Acceptance Criteria (Given/When/Then):**
    - **Given** pengguna menjalankan `radian-design studio`, **When** server lokal (`127.0.0.1` saja) terbuka di browser, **Then** `SCR-01` menampilkan 3 kartu pintu masuk, *Recent Projects*, & *Settings (BYOK/Ollama)*; di `SCR-02` edit token di form visual atau Markdown/YAML langsung menyinkronkan CSS Variables dalam < 100 ms dengan indikator Linter & *Auto-Fix Lightness*; dan `SCR-03` mengekspor berkas ke direktori proyek yang diizinkan tanpa menulis rahasia.
  - **Pagar:**
    - `allowed_paths`: `src/radian_design/studio/**`, `src/radian_design/cli.py`, `tests/**`
    - `forbidden_paths`: `.env*`, `*.pem`, `*.key`, `secrets/`, `.rakit/`
  - **To-do:**
    - [x] Bangun server FastAPI/Starlette terikat ketat ke `127.0.0.1` (`radian-design studio` + `webbrowser.open`) dengan endpoint API: `POST /api/projects/open`, `POST /api/tokens/oklch-ramp`, `POST /api/extract/image`, `PUT /api/projects/current`, `POST /api/export`, dan settings BYOK/Ollama.
    - [x] Bangun UI `SCR-01` (Start/Import Hub: 3 pintu masuk, *Recent Projects*, *Settings* BYOK/Ollama, pengingat hak cipta ekstraksi gambar, dan 4 state wajib).
    - [x] Bangun UI `SCR-02` Topbar (indikator Linter/WCAG, Light/Dark toggle, Export) + Panel Kiri Editor 2-Way Live Sync (Visual Tokens <-> Markdown/YAML) & tombol *Auto-Fix Lightness* + perilaku responsif (< 1024px tab switcher).
    - [x] Bangun UI `SCR-03` (Export & Sync Modal: checkbox 5 format, preview diff/kode, *Copy for Google Stitch*, validasi path tulis) dan tulis integration test `httpx.AsyncClient`.

- [x] **Specimen Canvas 5 Studi Kasus & Content Stress-Test Toggles**
  - **Rujukan:** `FR-06`, `FR-07`, `US-06`, `US-07`, `SCR-02`, `TC-06`, `TC-07`
  - **Acceptance Criteria (Given/When/Then):**
    - **Given** `DESIGN.md` aktif di `SCR-02` (Studio Workspace), **When** pengguna berpindah antar 5 tab studi kasus (*Token Sheet*, *SaaS Dashboard*, *Auth & Form*, *Landing Page*, *E-Commerce*) serta mengaktifkan *Long Text Overflow*, *Empty State*, *Error State*, *Light/Dark Mode*, dan *Mobile 390px* vs *Desktop 1440px*, **Then** seluruh komponen merender CSS Variables aktif tanpa error konsol dan tanpa horizontal overflow pada lebar 390px.
  - **Pagar:**
    - `allowed_paths`: `src/radian_design/studio/static/**`, `src/radian_design/studio/templates/**`, `tests/**`
    - `forbidden_paths`: `.env*`, `*.pem`, `*.key`, `secrets/`, `.rakit/`
  - **To-do:**
    - [x] Implementasikan renderer CSS Variables live dari Canonical Model ke container Specimen Canvas (< 100 ms update).
    - [x] Bangun 5 template studi kasus komponen nyata: (1) Token/Styleguide Sheet, (2) SaaS Dashboard, (3) Auth & Form, (4) Landing Page, (5) E-Commerce.
    - [x] Bangun kontrol *Content Stress-Test* (*Normal*, *Long Overflow*, *Empty State*, *Error State*) dan toggle *Viewport* (*1440px* vs *390px*) + *Light/Dark Mode*.
    - [x] Tulis test verifikasi rendering & kontrak CSS Variables untuk seluruh 5 studi kasus dan mode stress-test.

- [x] **Static Web Playground (100% Client-Side HTML/CSS/JS)**
  - **Rujukan:** `FR-10`, `US-10`, `ADR-03`, `SCR-04`, `TC-10`
  - **Acceptance Criteria (Given/When/Then):**
    - **Given** folder `playground/` dibuka di browser tanpa backend Python atau server AI, **When** pengguna memilih preset, mengubah token warna/radius, menguji Specimen Canvas, dan menekan *Copy CSS / Download DESIGN.md*, **Then** seluruh perhitungan kontras, pembaruan Canvas, dan unduhan file bekerja 100% di sisi klien dengan banner ajakan CLI lokal untuk fitur Image-to-`DESIGN.md`.
  - **Pagar:**
    - `allowed_paths`: `playground/**`, `tests/**`
    - `forbidden_paths`: `.env*`, `*.pem`, `*.key`, `secrets/`, `.rakit/`
  - **To-do:**
    - [x] Bangun struktur `playground/` statis murni (`index.html`, `app.js`, `styles.css`) dengan preset desain bawaan dan editor token ringkas.
    - [x] Porting kalkulator kontras WCAG, Specimen Canvas ringkas, dan generator ekspor `theme.css` / `DESIGN.md` ke JavaScript client-side tanpa dependensi server.
    - [x] Tambahkan validasi hex/kontras inline, banner ajakan instalasi CLI lokal (`uv tool install radian-design`), dan tombol *Copy CSS* / *Download DESIGN.md*.
    - [x] Tambahkan smoke test untuk memastikan aset `playground/` lengkap dan bebas referensi server/rahasia.

- [x] **CI/CD GitHub Actions, Release Gate v0.1 & Dokumentasi Pengguna**
  - **Rujukan:** `docs/07-QA-UAT.md`, `docs/08-DEPLOYMENT-CICD.md`, `docs/09-LEGAL-COMPLIANCE.md`
  - **Acceptance Criteria (Given/When/Then):**
    - **Given** seluruh fitur v0.1 selesai, **When** workflow CI dijalankan pada PR/push ke `main` dan tag `v*`, **Then** `ruff`, type check, dan `pytest` lulus di Linux/Windows/macOS (Python 3.11 & 3.12), ukuran `.whl` < 15 MB, uji `uv tool install` bersih lulus, lisensi MIT & `SECURITY.md` tersedia, serta `docs/USER_GUIDE.md`, `docs/FAQ.md`, dan `docs/HELP.md` terbarui.
  - **Pagar:**
    - `allowed_paths`: `.github/workflows/**`, `LICENSE`, `SECURITY.md`, `README.md`, `docs/**`
    - `forbidden_paths`: `.env*`, `*.pem`, `*.key`, `secrets/`, `.rakit/`
  - **To-do:**
    - [x] Buat `.github/workflows/ci.yml` (matrix Ubuntu/Windows/macOS, Python 3.11 & 3.12: `ruff`, `mypy`/`pyright`, `pytest` coverage >= 85% core, cek ukuran wheel < 15 MB, uji `uv tool install`).
    - [x] Buat `.github/workflows/release.yml` (PyPI Trusted Publishing OIDC pada tag `v*` dan deploy statis `playground/` ke GitHub Pages).
    - [x] Tambahkan `LICENSE` (MIT) dan `SECURITY.md` (prosedur pelaporan keamanan & takedown hak cipta 7 hari kerja).
    - [x] Lengkapi `docs/USER_GUIDE.md`, `docs/FAQ.md`, `docs/HELP.md`, dan perbarui `README.md` dengan panduan instalasi, BYOK/Ollama, dan atribusi `@google/design.md`.

- [x] **Desain Wireframe & Sistem Desain UI/UX Studio via MCP Stitch**
  - **Rujukan:** `docs/05-WIREFRAME.md` (`SCR-01` s/d `SCR-04`), `FR-01`, `FR-06`, `FR-07`, `FR-10`, skill `design-stitch` & `stitch::generate-design`
  - **Acceptance Criteria (Given/When/Then):**
    - **Given** spesifikasi layar pada `docs/05-WIREFRAME.md` (`SCR-01` Start Hub, `SCR-02` Studio Workspace + 5 Specimen Canvas, `SCR-03` Export Modal, `SCR-04` Static Web Playground) dan MCP server `stitch` aktif, **When** proyek dan layar UI/UX di-generate serta diselaraskan dengan Design System di Google Stitch, **Then** seluruh layar referensi (`SCR-01`–`SCR-04`) beserta token/aset `DESIGN.md` hasil Stitch tersimpan terdokumentasi di `docs/stitch/` sebagai acuan wajib implementasi `W-005`, `W-006`, dan `W-007`.
  - **Pagar:**
    - `allowed_paths`: `docs/stitch/**`, `docs/05-WIREFRAME.md`, `TASKS.md`
    - `forbidden_paths`: `.env*`, `*.pem`, `*.key`, `secrets/`, `.rakit/`
  - **To-do:**
    - [x] Buat proyek `Radian Design` di MCP Stitch (`create_project`) dan definisikan Design System awal (`create_design_system`).
    - [x] Generate layar `SCR-01` (Start/Import Hub) dan `SCR-02` (Studio Workspace: Editor 2-Way Sync + Specimen Canvas) via `generate_screen_from_text` (desktop & mobile 390px).
    - [x] Generate layar `SCR-03` (Export & Sync Modal) dan `SCR-04` (Static Web Playground) serta terapkan Design System konsisten (`apply_design_system`).
    - [x] Unduh/simpan referensi HTML/screenshot & `DESIGN.md` hasil Stitch ke `docs/stitch/` sebagai kontrak visual untuk pengerjaan `W-005`, `W-006`, dan `W-007`.
