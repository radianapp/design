# 01 — Vision and Mission

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

## Vision

Menjadikan `DESIGN.md` sebagai jembatan visual yang nyata, teruji aksesibilitasnya, dan siap diekspor ke kode produksi bagi setiap developer maupun desainer—melalui studio lokal open source yang ringan, deterministik, dan bebas biaya server.

## Market Thesis

1. **AI coding semakin mendominasi pembuatan UI**, namun tanpa kontrak visual yang terstruktur, hasil generasi AI cenderung jatuh ke pola seragam (*AI slop*) dan tidak konsisten antar halaman. *(Observasi ekosistem AI coding 2026; asumsi perlu divalidasi lewat adopsi repo).*
2. **Format `DESIGN.md` mulai menjadi standar lintas alat** (didukung Google Stitch, Claude Code, Cursor, Gemini CLI, dan katalog komunitas seperti Foldline dan `designmd.app`).
3. **Celah alat bantu:** Ekosistem saat ini memiliki generator layar (Google Stitch) dan direktori template, tetapi belum memiliki **studio lokal Python** yang menggabungkan kalkulator warna OKLCH, pengujian visual pada studi kasus UI nyata (*Specimen Canvas*), dan kompilasi token ke berbagai stack tanpa ketergantungan Node.js.
4. **Efek pengungkit Open Source:** Dengan merilis alat ini secara open source (MIT), proyek langsung memberi nilai guna melalui *dogfooding* pada ekosistem Radian (`Dasa UI`, `radian-kit`) sekaligus membangun reputasi teknis tanpa tekanan biaya server atau monetisasi prematur.

## Personas

| Persona | Peran & Konteks | Masalah Utama | Tujuan Memakai Radian Design |
| --- | --- | --- | --- |
| **Raka (Solo / Vibe Coder)** | Membangun aplikasi web dengan Django/HTMX atau Next.js dibantu Claude Code / Cursor. | Tampilan antar halaman berubah-ubah; bingung memilih turunan warna dan cek kontras. | Membuat `DESIGN.md` cepat dari 1 warna atau screenshot referensi, lalu mengekspor CSS/Tailwind siap pakai. |
| **Dina (UI/UX Designer)** | Merancang desain di Figma atau Google Stitch untuk tim developer. | Sulit menerjemahkan *art direction* menjadi aturan yang dipatuhi coding agent. | Mengimpor `DESIGN.md` dari Stitch, menguji teks panjang/error di Specimen Canvas, dan menyerahkan paket token bersih ke tim dev. |
| **Bima (Maintainer Ekosistem)** | Pengembang `radian-kit` / design system internal. | Butuh cara standar memelihara dan memvalidasi tema lintas proyek. | Mengotomatiskan validasi WCAG dan ekspor token `oklch` dari satu sumber kebenaran. |

## Monetization and Unit Economics

**Radian Design v0.1–v0.2 berfokus 100% sebagai proyek Open Source (MIT) tanpa target monetisasi langsung.**

- **Biaya Operasional Maintainer:** **Rp0/bulan** (atau mendekati nol). Aplikasi berjalan di mesin pengguna; fitur AI menggunakan **BYOK (Bring Your Own Key)** atau **Ollama lokal**; demo publik berupa **Static Web Playground** di hosting statis gratis (GitHub Pages / Cloudflare Pages).
- **Biaya per Pengguna Aktif bagi Maintainer:** **Rp0** (tidak ada backend compute, database cloud, atau kuota Vision LLM yang ditanggung maintainer).
- **Opsi Keberlanjutan Masa Depan (Opsional, di luar ruang lingkup v0.1):** Jika komunitas berkembang, keberlanjutan dapat didukung secara organik lewat GitHub Sponsors atau paket *Pro Design & Component Packs* terpisah (menjual *isi* kurasi kode siap pakai, bukan mengunci *wadah* open source-nya).

## Anti-goals

1. **Bukan pengganti Google Stitch atau Figma:** Radian Design tidak menyediakan *infinite canvas* untuk menggambar bebas atau men-generate puluhan variasi layar penuh dari prompt teks.
2. **Bukan layanan SaaS hosted ber-backend AI:** Tidak ada registrasi akun, penyimpanan data desain di cloud, atau penagihan kredit API di v0.1–v0.2.
3. **Bukan kloning langsung aset bermerek:** Fitur Image-to-`DESIGN.md` mengekstrak sistem warna, proporsi, dan tipografi—bukan menyalin logo, foto, atau teks hak cipta pihak lain.
4. **Tidak mewajibkan Node.js / `npx`:** Seluruh alur inti wajib berjalan murni di lingkungan Python.
