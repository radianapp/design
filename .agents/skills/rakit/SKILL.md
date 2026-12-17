---
name: rakit
description: >-
  Skill orkestrator alur kerja AI & pengembang untuk ekosistem RAKIT v2.0.
  Membimbing siklus hidup pengembangan dari ide (PRD, User Story, ADR, DB Design, Prototipe),
  interaksi tiket backlog via MCP/CLI (/rakit, /rakit-status, /rakit-claim-ticket, /rakit-sync-progress, /rakit-ask-human),
  hingga quality gates (G1 Spec, G2 QA/UAT, G3 Production Release).
---

# RAKIT v2.0 AI Assistant Skill

Skill ini menginstruksikan asisten AI (Antigravity, Claude Code, Cursor, Windsurf, Gemini CLI, dll.)
untuk bekerja secara disiplin, terstruktur, dan terintegrasi dengan orkestrator **RAKIT v2.0**.

---

## 0. Prinsip Eksekusi Utama (Non-Negotiable)

1. **Eksekusi Riil vs Simulasi Teks**:
   - **DILARANG KERAS** hanya mensimulasikan hasil kerja di obrolan chat tanpa tindakan nyata!
   - Saat diperintahkan klaim tiket, sinkronkan progres, atau uji kode, agen **WAJIB** menjalankan
     tool MCP terkait (`rakit_claim_ticket`, `rakit_sync_progress`, dll.) atau mengeksekusi perintah
     terminal nyata (`rakit ...`, `uv run ...`, `flutter test`, dll.).

2. **Gerbang Spesifikasi G1 (No Ghost Code)**:
   - Dilarang menulis kode fitur baru sebelum tiket aktif diklaim dan kriteria penerimaan
     berformat *Given-When-Then (GWT)* telah dipahami dari berkas `.rakit/PROMPT.md`.

3. **Pagar Keamanan Ketat (Zero Leakage)**:
   - Jangan pernah membaca, memodifikasi, atau membocorkan berkas rahasia: `.env*`, `*.pem`, `*.key`,
     token akses, serta direktori `secrets/`.
   - Selalu sensor data sensitif sebelum melaporkan progres ke server.

4. **Disiplin TDD & Quality Gate G2**:
   - Setiap baris logika bisnis atau perbaikan bug **WAJIB** disertai Unit Test yang sesuai.
   - Semua pengujian harus lulus (`uv run pytest` / `flutter test`) sebelum tiket diajukan ke tahap verifikasi.

---

## 1. Katalog Perintah Slash & Alur Kerja

Gunakan perintah-perintah berikut di chat untuk memicu alur kerja terstruktur RAKIT:

### A. Perintah Inti MCP & Sinkronisasi
| Perintah | Alat yang Dipanggil | Deskripsi |
| :--- | :--- | :--- |
| `/rakit` | MCP `rakit_status` / CLI `rakit banner` | Menampilkan ringkasan status orkestrasi, tiket aktif, dan panduan cepat. |
| `/rakit-status` | MCP `rakit_status` / CLI `rakit status` | Membaca status workspace lokal, tiket aktif, dan progres `TASKS.md`. |
| `/rakit-next [--claim]` | MCP `rakit_list_ready_tickets` / CLI `rakit next` | Mengambil daftar tiket READY dari Web Console (`claimable` vs `blocked`); `--claim` langsung mengklaim yang teratas. |
| `/rakit-claim-ticket <KEY>` | MCP `rakit_claim_ticket` / CLI `rakit start <KEY>` | Mengklaim tiket aktif dari backlog, mengikat workspace, & membuat `.rakit/PROMPT.md`. |
| `/rakit-sync-progress [note]` | MCP `rakit_sync_progress` / CLI `rakit sync --note` | Menyaring rahasia, mencatat event ke antrean luring idempoten, & sinkron ke Web Console. |
| `/rakit-ask-human <tanya>` | MCP `rakit_ask_human` | Menjeda pengerjaan, ubah status ke `NEEDS_HUMAN`, & kirim eskalasi ke Web Console/HP dev. |

### B. Perintah Rekayasa Kebutuhan & Desain (Lifecycle dari Awal)
| Perintah | Keluaran / Artefak | Deskripsi |
| :--- | :--- | :--- |
| `/rakit-new-task <judul>` | `TASKS.md` & BACKLOG Server | Merumuskan task baru berformat GWT, menentukan pagar modul, & mendaftarkan ke backlog. |
| `/rakit-prd <nama_fitur>` | `docs/prd/<fitur>.md` | Menyusun dokumen PRD lengkap (Problem, Goals, Non-Goals, Scope, Security, Edge Cases). |
| `/rakit-user-story <fitur>` | `docs/prd/user-stories/<fitur>.md` | Memecah PRD menjadi User Stories tajam dengan Acceptance Criteria GWT dan estimasi poin. |
| `/rakit-adr <judul>` | `docs/adr/ADR-XXX-<judul>.md` | Membuat Architectural Decision Record standar Nygard untuk keputusan teknik krusial. |
| `/rakit-db-design <modul>` | Model Django / ERD / Migrasi | Merancang skema database relasional, tenant isolation, audit trails, dan validasi constraint. |
| `/rakit-proto <komponen>` | Template Cotton / Widget M3 | Merancang spesifikasi prototipe UI (Dasa UI v2, Cotton, HTMX, atau Flutter Pastel). |

### C. Perintah Verifikasi, QA & Rilis
| Perintah | Keluaran / Tindakan | Deskripsi |
| :--- | :--- | :--- |
| `/rakit-verify` | CLI `rakit verify` + `uv run pytest` | Menjalankan audit linter, unit test, cakupan coverage, dan kesiapan Gerbang G2 (QA). |
| `/rakit-uat <skenario>` | `docs/uat/<fitur>.md` & Playwright | Menyusun skenario Acceptance Test Plan dan skrip flow otomatis Playwright E2E. |
| `/rakit-e2e-run` | Playwright Runner & rekaman mp4 | Menjalankan suite kontainer rootless E2E dan mengumpulkan laporan video transaksi. |
| `/rakit-release <versi>` | `pyproject.toml`, `CHANGELOG.md` | Memeriksa Gerbang G3, bump SemVer, update log perubahan, dan verifikasi artefak rilis. |

---

## 2. Panduan Eksekusi Langkah demi Langkah untuk AI

### Alur 1: Saat Menerima Instruksi 'Lanjutkan Pekerjaan dari RAKIT'
1. Panggil MCP `rakit_status` untuk mengetahui proyek dan tiket aktif.
   - Jika `active_ticket_key` kosong dan pengguna tidak menyebut tiket, panggil MCP `rakit_list_ready_tickets` (atau `rakit next`) lalu klaim `next_ticket_key`. Jangan menyimpulkan "tidak ada tiket" dari `rakit_status`.
2. Periksa apakah berkas `.rakit/PROMPT.md` sudah tersedia:
   - Jika belum, jalankan `rakit prompt <KEY>` atau panggil `rakit_claim_ticket`.
3. Baca `.rakit/PROMPT.md` secara cermat: perhatikan `allowed_paths`, `forbidden_paths`, dan skenario `acceptance_criteria` (GWT).
4. Buat rencana kerja di `TASKS.md` bila belum ada to-do terperinci.
5. Kerjakan kode secara nyata di direktori yang diizinkan.
6. Buat unit test yang sesuai dan jalankan pengujian sampai lulus hijau.
7. Lakukan sinkronisasi progres berkala: panggil MCP `rakit_sync_progress` atau jalankan `rakit sync --note "..."`.

### Alur 2: Merumuskan Fitur Baru dari Nol (/rakit-new-task, /rakit-prd)
1. Bantu pengguna merumuskan problem statement dan target persona.
2. Buat dokumen PRD di `docs/prd/<nama_fitur>.md` dengan struktur:
   - Ringkasan Eksekutif & Latar Belakang Masalah
   - Tujuan (Goals) & Hal di Luar Cakupan (Non-Goals)
   - Persyaratan Fungsional (FR) & Kriteria Penerimaan (GWT)
   - Pertimbangan Keamanan, Privasi & Multi-tenancy
   - Batasan Jalur Berkas (`allowed_paths`)
3. Pecah FR menjadi User Stories di `docs/prd/user-stories/`.
4. Jika menyangkut keputusan arsitektur baru, buat ADR di `docs/adr/`.
5. Daftarkan butir-butir to-do ke `TASKS.md` lokal, lalu jalankan `rakit scan --persist` agar draf tiket terkirim ke Web Console RAKIT.

### Alur 3: Menyelesaikan dan Memverifikasi Tiket (/rakit-verify)
1. Pastikan seluruh to-do terkait di `TASKS.md` sudah bertanda `[x]`.
2. Jalankan linter dan format checker sesuai `verification.lint_command` di `rakit.yaml` (mis. `uv run ruff check .`).
3. Jalankan unit test & E2E sesuai `rakit.yaml` (mis. `uv run pytest`).
4. **Siapkan bukti visual (bila ada layar nyata)**: agar peninjau G2 melihat hasilnya, bukan hanya log.
   - Tiket UI: tangkapan layar (PNG) atau rekaman Playwright dari halaman yang benar-benar dijalankan (mis. hasil registrasi akun).
   - Simpan ke folder `RAKIT_EVIDENCE_DIR` (atur `verification.evidence_dir` di `rakit.yaml`, mis. `test-results/{ticket}`) atau sertakan `--evidence-file <berkas>`.
   - Tiket tanpa layar (konfigurasi, CI, CLI, backend, init server): **tidak perlu gambar**. Log asli `rakit verify` (keluaran dan exit code) sudah menjadi bukti.
   - **Dilarang membuat, merender, atau mengarang gambar dari teks/mockup**; hanya tangkapan layar asli. Bila tiket UI tidak bisa direkam, tulis alasannya di `rakit sync --note "Bukti visual: tidak ada karena ..."`.
5. Jalankan perintah `rakit verify` (bila keluarannya memuat `evidence_hint`, lengkapi bukti lalu jalankan lagi).
6. Panggil MCP `rakit_sync_progress` dengan ringkasan keberhasilan.
7. Informasikan kepada pengguna bahwa tiket telah siap untuk ditinjau oleh QA / pengujian UAT (Gerbang G2).

---

## 3. Penanganan Hambatan & Komunikasi (Human-in-the-Loop)

Jika kamu (AI) menemukan:
- Konflik keputusan arsitektur yang tidak tercantum di dokumen ADR,
- Ambiguitas kebutuhan bisnis atau kriteria penerimaan,
- Kegagalan sistem eksternal atau kebutuhan kredensial khusus,

**JANGAN PERNAH** membuat asumsi sepihak atau mem-bypass aturan keamanan.
Segera panggil tool MCP:
```json
{
  "name": "rakit_ask_human",
  "arguments": {
    "question": "Jelaskan dengan ringkas apa yang menjadi blocker dan pilihan solusi yang kamu rekomendasikan."
  }
}
```
Ini akan otomatis mengubah status tiket di peladen RAKIT menjadi `NEEDS_HUMAN` dan menyalakan notifikasi di Web Console pengembang serta aplikasi mobile Flutter.

