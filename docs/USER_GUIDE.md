# Panduan Pengguna — Radian Design (v0.1)

**Radian Design** adalah studio lokal *open source* berbasis Python untuk merancang, menguji secara visual, memvalidasi aksesibilitas WCAG, dan mengekspor spesifikasi `DESIGN.md`.

## 1. Instalasi Cepat (Tanpa Node.js)

```bash
uv tool install radian-design
```

Atau di lingkungan pengembangan lokal:

```bash
uv sync
uv run radian-design --help
```

## 2. Memulai Local Web Studio

Jalankan perintah berikut di terminal:

```bash
radian-design studio
```

Server lokal akan aktif di `http://127.0.0.1:8420` dan otomatis membuka tab browser.

### Tiga Pintu Masuk di Start Hub (`SCR-01`)
1. **New from Scratch + OKLCH:** Masukkan 1 warna primer (mis. `#086AD8`) dan 1 warna netral (`#64748B`), lalu klik **Generate OKLCH Ramp** untuk menghasilkan 16 token Light & Dark Mode yang lolos WCAG AA.
2. **Import DESIGN.md / Code:** Unggah atau buka file `DESIGN.md`, `theme.css`, atau W3C `tokens.json`.
3. **Extract from Image:** Unggah screenshot UI (`.png`/`.jpg`/`.webp`). Pillow mengekstrak palet hex dominan secara deterministik terlebih dahulu, lalu Vision AI (BYOK atau Ollama lokal) melengkapi tipografi, atmosfer, dan *Do's & Don'ts*.
   > **Catatan Hak Cipta:** Fitur ini hanya mengekstrak abstraksi warna & proporsi, bukan logo/font berhak cipta.

Atau pilih salah satu **Curated Visual Presets** (*Nusantara SaaS*, *Editorial Serif*, *Volta Dark Studio*, *Emerald Fintech*, *Glass Bloom*) untuk langsung masuk ke Workspace.

## 3. Mengedit & Menguji di Studio Workspace (`SCR-02`)

- **Panel Kiri (Editor):**
  - Tab **Visual Tokens**: Ubah warna semantik, lihat skor kontras WCAG AA/AAA secara langsung, dan klik **Auto-Fix Lightness** jika ada pasangan yang gagal (< 4.5:1).
  - Tab **Markdown / YAML**: Edit `DESIGN.md` secara langsung dengan sinkronisasi dua arah (*2-Way Live Sync*) ke Specimen Canvas.
- **Panel Kanan (Specimen Canvas):**
  - Uji tampilan pada 5 studi kasus nyata: **Token Sheet**, **SaaS Dashboard**, **Auth & Form**, **Landing Page**, dan **E-Commerce**.
  - Gunakan dropdown **Content Stress-Test** (*Normal*, *Long Overflow*, *Empty State*, *Error State*), toggle **Light/Dark Mode**, serta toggle viewport **1440px** vs **390px**.

## 4. Validasi & Ekspor via CLI atau Modal (`SCR-03`)

- **Via Studio:** Klik **Export & Sync**, pilih format target (`DESIGN.md`, `theme.css`, `dasa-ui-tokens.css`, `tailwind.theme.json`, `tokens.json`), tentukan folder proyek tujuan, lalu klik **Export Selected Files** (atau **Copy for Google Stitch**).
- **Via CLI:**
  ```bash
  radian-design lint DESIGN.md --fix
  radian-design export DESIGN.md --target dasa-ui --out-dir ./src/styles
  radian-design cache clear
  ```

## 5. Static Web Playground (Tanpa Instalasi)

Buka folder `playground/index.html` di browser (atau versi GitHub Pages) untuk mencoba preset, kalkulator kontras WCAG, Specimen Canvas, dan tombol **Copy CSS** / **Download DESIGN.md** 100% di sisi klien.
