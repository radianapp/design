# FAQ — Pertanyaan yang Sering Diajukan

### 1. Apakah Radian Design membutuhkan Node.js atau `npx`?
**Tidak.** Seluruh inti aplikasi (parser `DESIGN.md`, kalkulator OKLCH, auditor WCAG, ekstraktor Pillow, dan Local Studio) berjalan 100% di Python 3.11+.

### 2. Apakah API key BYOK saya aman dan tidak ikut ter-commit ke Git?
**Ya.** Kredensial BYOK tidak pernah disimpan di folder proyek. Di **Settings (BYOK / Ollama)**, Anda cukup mengisi nama environment variable (mis. `OPENAI_API_KEY`) yang disimpan di `~/.config/radian-design/config.toml` (izin `0600` di POSIX).

### 3. Apa yang terjadi jika Ollama mati atau kuota API cloud habis saat *Extract from Image*?
Aplikasi tetap aman dan tidak kehilangan progres: ekstraksi warna deterministik dari **Pillow** tetap ditampilkan dengan palet fallback yang sudah lolos WCAG AA, disertai pesan error AI yang jelas.

### 4. Apakah gambar screenshot yang diunggah disimpan permanen?
**Tidak.** Gambar diproses di memori dan tidak disimpan ke database. SQLite `state.db` hanya menyimpan hash SHA-256 beserta array warna hex di `extraction_cache` (TTL 30 hari) dan dapat dihapus kapan saja lewat `radian-design cache clear`.

### 5. Apakah Static Web Playground bisa melakukan *Image-to-DESIGN.md*?
**Tidak.** Static Web Playground berjalan 100% statis di browser tanpa backend AI. Untuk *Image-to-DESIGN.md* dan sinkronisasi file Git lokal, instal CLI lokal via `uv tool install radian-design`.
