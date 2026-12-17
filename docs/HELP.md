# HELP — Daftar Pesan Error & Solusi

| Kode / Pesan Error | Penyebab | Solusi |
| --- | --- | --- |
| `Invalid YAML frontmatter (line N)` | Format YAML di bagian atas `DESIGN.md` tidak valid (mis. tanda kutip atau kurung belum ditutup). | Periksa baris yang ditunjuk di tab **Markdown / YAML** Studio; parser tetap memuat bagian lain secara *best-effort*. |
| `WCAG_AA_FAIL: [...] has contrast X:1 (< 4.5:1)` | Rasio kontras warna teks terhadap latar belakang di bawah standar WCAG 2.1 AA (4.5:1). | Klik **Auto-Fix Lightness** di Studio atau jalankan `radian-design lint DESIGN.md --fix` di CLI. |
| `MISSING_API_KEY: Environment variable '...' is empty or unset` | Nama env var di `api_key_ref` belum di-set di terminal sebelum menjalankan `radian-design studio`. | Set env var di shell Anda (mis. `$env:OPENAI_API_KEY="sk-..."`) atau beralih ke provider `ollama` lokal. |
| `AUTH_ERROR (HTTP 401 / 403)` | API key BYOK salah, kedaluwarsa, atau kuota habis. | Perbarui API key pada environment variable Anda. Hasil palet Pillow tetap dapat langsung dipakai. |
| `UNREACHABLE: Failed to reach ollama endpoint` | Service Ollama lokal belum berjalan di `http://127.0.0.1:11434`. | Jalankan `ollama serve` dan pastikan model vision (mis. `qwen2.5vl`) sudah di-pull, atau ubah URL di Settings. |
| `PathSecurityError: Export directory ... is outside allowed root` | Target ekspor mencoba menulis di luar direktori proyek yang sedang dibuka. | Pilih direktori tujuan di dalam folder proyek aktif. |
