# 08 — Deployment, Distribution and CI/CD

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

## Environments

1. **Local Development:** Python 3.11+, `uv` virtual environment, hot-reload `uvicorn` untuk Local Studio.
2. **PyPI Distribution (Produksi CLI):** Paket Python `radian-design` di PyPI (diinstal pengguna via `uv tool install radian-design` atau `pipx install radian-design`).
3. **Static Web Playground (Produksi Web):** Hosting statis murni (GitHub Pages atau Cloudflare Pages) tanpa server aplikasi atau database.

## Services and Workers

- **Tidak ada server backend atau background worker di cloud** pada v0.1–v0.2 (sesuai D-03).
- Seluruh proses berjalan sebagai proses lokal tunggal (`127.0.0.1`) di perangkat pengguna saat perintah `radian-design studio` dijalankan.

## Network and Security

- **Local Studio Binding:** Server lokal wajib mengikat hanya ke `127.0.0.1` (bukan `0.0.0.0`) agar tidak terekspos ke jaringan publik/LAN.
- **CORS & CSP:** Static Web Playground tidak mengirim data ke server mana pun; Local Studio menerapkan validasi path file agar tidak menulis di luar direktori proyek yang dipilih pengguna.
- **API Key Isolation:** Kunci BYOK tidak pernah dikirim ke server pihak ketiga selain endpoint LLM yang dipilih eksplisit oleh pengguna, dan tidak pernah ditulis ke folder proyek Git.

## Scheduling & Automation (CI/CD via GitHub Actions)

- **On Pull Request / Push to `main`:**
  - Lint (`ruff`), type check (`mypy`/`pyright`), dan `pytest` di matrix OS (Ubuntu, Windows, macOS) dengan Python 3.11 & 3.12.
  - Verifikasi ukuran wheel < 15 MB dan uji instalasi bersih `uv tool install`.
- **On Release Tag (`v*`):**
  - Build wheel & sdist, publikasi otomatis ke PyPI menggunakan *Trusted Publishing* (OIDC, tanpa token statis jangka panjang).
  - Build & deploy otomatis folder `playground/` ke GitHub Pages / Cloudflare Pages.

## Backup and Restore

- **Source Code & Playground:** Tersimpan di GitHub dengan tag rilis SemVer.
- **Data Pengguna:** Berada di repositori Git masing-masing pengguna (`DESIGN.md`); pencadangan mengikuti alur Git pengguna.

## Monitoring and Alerts

- Karena tidak ada server backend, tidak diperlukan monitoring infrastruktur. Pelacakan kualitas rilis dilakukan melalui GitHub Issues dan hasil CI workflow.

## Rollback

- **CLI PyPI:** Jika rilis bermasalah, lakukan *yank* versi bermasalah di PyPI dan arahkan pengguna ke versi stabil sebelumnya (`uv tool install radian-design==0.1.x`).
- **Static Playground:** *Revert* commit di branch rilis dan jalankan ulang workflow deploy statis (< 2 menit).

## Cost Estimate

| Komponen | Estimasi Biaya Bulanan | Asumsi |
| --- | --- | --- |
| PyPI Package Hosting | Rp0 | Proyek open source publik |
| GitHub Actions CI/CD | Rp0 | Repositori open source publik (kuota gratis GitHub) |
| Static Web Playground | Rp0 | GitHub Pages / Cloudflare Pages free tier (bandwidth statis) |
| Vision LLM API | Rp0 (ditanggung user via BYOK/Ollama) | Tidak ada proxy atau akun hosted di v0.1–v0.2 |
| **Total Biaya Maintainer** | **Rp0 / bulan** | Sesuai syarat verdict `layak-dengan-syarat` (D-06) |
