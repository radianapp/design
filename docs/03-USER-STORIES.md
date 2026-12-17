# 03 — User Stories

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

## Actors

- **Developer / Designer (User):** Pengguna lokal yang menjalankan CLI, Local Web Studio, atau Static Web Playground.
- **Vision LLM (BYOK / Ollama):** Penyedia AI eksternal atau lokal yang dikonfigurasi user khusus untuk interpretasi gambar.

## Epics

- **EP-01:** Memulai & Mengelola Sistem Desain (`FR-01`, `FR-02`, `FR-03`, `FR-04`)
- **EP-02:** Validasi & Pengujian Visual di Specimen Canvas (`FR-05`, `FR-06`, `FR-07`, `FR-08`)
- **EP-03:** Ekspor Kode, Sinkronisasi Stitch & Playground Publik (`FR-09`, `FR-10`)

## Stories

### US-01 — Membuka Studio Lokal Tanpa Node.js (`FR-01`)
**Sebagai** Developer, **saya ingin** menjalankan satu perintah CLI Python untuk membuka Studio visual di browser lokal, **sehingga** saya bisa mulai merancang `DESIGN.md` tanpa menginstal Node.js.
- **Given** `radian-design` sudah terinstal via `uv tool install`,
- **When** saya menjalankan `radian-design studio`,
- **Then** server lokal berjalan di `127.0.0.1` dan membuka antarmuka Studio dalam waktu < 3 detik.

### US-02 — Membuat Palet Lengkap dari Satu Warna Primer via OKLCH (`FR-02`)
**Sebagai** Developer, **saya ingin** memasukkan 1 warna primer dan 1 warna netral di wizard, **sehingga** sistem otomatis menghasilkan token Light & Dark Mode yang harmonis dan lolos kontras.
- **Given** saya berada di menu *New from Scratch*,
- **When** saya memilih warna primer `#086AD8` dan menekan *Generate OKLCH Ramp*,
- **Then** sistem menghasilkan minimal 12 token semantik (`primary`, `on-primary`, `surface`, `on-surface`, `border`, dll.) untuk Light & Dark Mode beserta rasio kontras WCAG masing-masing pasangan.

### US-03 — Mengimpor `DESIGN.md` dari Google Stitch atau File Kode (`FR-03`)
**Sebagai** Designer, **saya ingin** mengimpor file `DESIGN.md` hasil ekspor Google Stitch atau `theme.css`, **sehingga** saya dapat memvalidasi dan mengeditnya secara visual.
- **Given** saya memiliki file `DESIGN.md` valid atau parsial,
- **When** saya mengunggah atau membuka file tersebut di Studio,
- **Then** seluruh token warna, tipografi, dan aturan Markdown termuat ke Canonical Model dan langsung tampil di Canvas.

### US-04 — Mengekstrak Draf `DESIGN.md` dari Screenshot (`FR-04`)
**Sebagai** Developer, **saya ingin** mengunggah screenshot aplikasi referensi dan memakai API key BYOK atau Ollama saya, **sehingga** saya mendapat draf `DESIGN.md` dengan warna akurat.
- **Given** saya telah mengisi API key BYOK atau endpoint Ollama di pengaturan global,
- **When** saya mengunggah screenshot `.png` pada menu *Extract from Image*,
- **Then** Pillow mengekstrak kode hex dominan dan proporsi area terlebih dahulu, lalu Vision AI menghasilkan draf `DESIGN.md` yang langsung terbuka di editor.

### US-05 — Memvalidasi Kelengkapan & Kontras WCAG (`FR-05`)
**Sebagai** Designer, **saya ingin** melihat peringatan otomatis saat kombinasi warna teks dan latar tidak memenuhi rasio kontras 4.5:1, **sehingga** desain saya tetap aksesibel.
- **Given** sistem desain aktif memiliki pasangan `on-surface` dan `surface` dengan kontras 2.8:1,
- **When** Linter berjalan (otomatis atau via `radian-design lint`),
- **Then** Linter menampilkan peringatan WCAG AA gagal dan menyediakan tombol *Auto-Fix Lightness* untuk memperbaikinya.

### US-06 — Menguji Tampilan pada 5 Studi Kasus di Specimen Canvas (`FR-06`)
**Sebagai** Developer, **saya ingin** melihat hasil token `DESIGN.md` saya diterapkan ke contoh Dashboard, Form Auth, Landing Page, dan E-Commerce, **sehingga** saya tahu apakah sistem desainnya bekerja di UI nyata.
- **Given** `DESIGN.md` aktif di Studio,
- **When** saya berpindah tab studi kasus di Specimen Canvas,
- **Then** seluruh komponen pada studi kasus tersebut langsung berubah mengikuti CSS Variables dari token aktif.

### US-07 — Melakukan Stress-Test Konten & Mode Layar (`FR-07`)
**Sebagai** Designer, **saya ingin** menguji teks sangat panjang, *empty state*, error form, Dark Mode, dan lebar 390px di Canvas, **sehingga** saya bisa menemukan cacat tata letak sebelum coding dimulai.
- **Given** saya sedang melihat studi kasus *SaaS Dashboard* atau *Auth Form*,
- **When** saya mengaktifkan toggle *Long Text Overflow* dan beralih ke viewport *Mobile 390px*,
- **Then** Canvas menyesuaikan lebar ke 390px dan menampilkan teks panjang untuk memverifikasi *wrapping* serta keterbacaan.

### US-08 — Menyinkronkan Edit Visual dan Markdown secara Live (`FR-08`)
**Sebagai** Developer, **saya ingin** mengedit token di panel form maupun langsung di teks Markdown dan melihat Canvas berubah seketika, **sehingga** tidak terjadi ketidakcocokan antara visual dan file teks.
- **Given** Studio sedang terbuka dengan panel Editor dan Specimen Canvas berdampingan,
- **When** saya mengubah nilai `radius.md` dari `8px` menjadi `16px` di form atau YAML,
- **Then** Canvas memperbarui sudut seluruh kartu dan tombol dalam < 100 ms.

### US-09 — Mengekspor ke Berbagai Stack & Menyimpan ke Proyek Git (`FR-09`)
**Sebagai** Developer, **saya ingin** mengekspor hasil akhir ke `DESIGN.md` (untuk Git & Google Stitch), `theme.css`, `tailwind.theme.json`, dan token Dasa UI `oklch`, **sehingga** siap langsung dipakai coding agent.
- **Given** `DESIGN.md` lolos Linter tanpa error kritis,
- **When** saya memilih target ekspor dan folder proyek tujuan,
- **Then** sistem menulis file output yang valid dan tidak menyertakan file konfigurasi rahasia apa pun ke dalam proyek.

### US-10 — Mencoba Studio via Static Web Playground (`FR-10`)
**Sebagai** Calon Pengguna, **saya ingin** membuka versi web statis di browser tanpa menginstal apa pun, **sehingga** saya bisa mencoba Specimen Canvas dan mengekspor CSS sebelum menginstal CLI lokal.
- **Given** saya membuka URL Static Web Playground,
- **When** saya memilih salah satu preset dan memodifikasi warna primer,
- **Then** Specimen Canvas langsung berubah dan tombol *Copy CSS / Download DESIGN.md* bekerja sepenuhnya di sisi klien.

## Matriks Keterlacakan FR ke User Story

| FR ID | Prioritas | User Story Terkait |
| --- | --- | --- |
| FR-01 | Must | US-01 |
| FR-02 | Must | US-02 |
| FR-03 | Must | US-03 |
| FR-04 | Must | US-04 |
| FR-05 | Must | US-05 |
| FR-06 | Must | US-06 |
| FR-07 | Should | US-07 |
| FR-08 | Should | US-08 |
| FR-09 | Must | US-09 |
| FR-10 | Should | US-10 |
