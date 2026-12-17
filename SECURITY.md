# Security & Copyright Takedown Policy

## Keamanan Kredensial (BYOK)
- **Radian Design** adalah aplikasi *Local-First* tanpa server backend atau telemetri.
- API key BYOK (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`) hanya dibaca dari environment variable lokal atau direferensikan di `~/.config/radian-design/config.toml` (izin `0600` di POSIX).
- Jangan pernah meng-commit file `.env*`, kunci privat, atau konfigurasi API key ke dalam repositori proyek.

## Pelaporan Kerentanan Keamanan
Jika Anda menemukan celah keamanan (misalnya *path traversal* pada exporter atau kebocoran kredensial):
1. Jangan membuka *public issue* untuk celah yang masih aktif.
2. Laporkan melalui **GitHub Security Advisories** pada repositori ini dengan langkah reproduksi yang jelas.

## Prosedur Takedown Hak Cipta / Merek
Apabila terdapat klaim pelanggaran hak cipta atau lisensi pada preset contoh atau aset di repositori maupun Static Web Playground:
- Ajukan laporan melalui **GitHub Issues** dengan label `copyright-takedown` beserta bukti kepemilikan dan path aset terdampak.
- Maintainer berkomitmen meninjau dan menghapus konten terdampak dalam waktu maksimal **7 hari kerja**.
