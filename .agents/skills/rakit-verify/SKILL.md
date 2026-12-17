---
name: rakit-verify
description: Audit mutu lokal (linter, pytest, coverage, TASKS.md) menuju Gerbang G2 (QA).
---

# /rakit-verify — Verifikasi Mutu Gerbang G2
1. Pastikan to-do terkait di `TASKS.md` sudah `[x]`.
2. Jalankan perintah `verification` dari `rakit.yaml` (`lint_command`, `test_command`).
   Bila kosong (mis. repo CSS/HTML murni), jalankan pemeriksaan yang berlaku di proyek dan
   laporkan buktinya; jangan mengarang perintah.
3. **SOP Wajib Lampirkan Ringkasan Hasil AI ke Tiket**: Tulis ringkasan hasil lengkap
   (ringkasan masalah, daftar file & perubahan, hasil linter & tes riil, catatan QA/UAT) ke
   `.rakit/ringkasan/<kategori>/ringkasan-<KEY>.txt` (`work/` untuk `W-*`, `qa/` untuk `QA-*`,
   `other/` untuk lainnya), kirim via
   `rakit sync --note-file .rakit/ringkasan/<kategori>/ringkasan-<KEY>.txt`,
   lalu sertakan berkas tersebut pada
   `rakit verify --evidence-file .rakit/ringkasan/<kategori>/ringkasan-<KEY>.txt`.
4. Jalankan `rakit verify` (sertakan
   `--evidence-file .rakit/ringkasan/<kategori>/ringkasan-<KEY>.txt` dan, bila
   ada bukti visual seperti tangkapan layar, rekaman, trace Playwright, atau log tambahan,
   tambahkan `--evidence-file PATH` lagi; png, jpg, webp, mp4, webm, zip, txt/log). Gambar
   dikompres otomatis lalu diunggah, sedangkan video hanya dicatat (nama, ukuran, sha256)
   kecuali `--upload-video`. Bila peninjau meminta video, `rakit verify` atau
   `rakit evidence sync` mengunggahnya. Jangan membuat berkas bukti tiruan.
5. Panggil `rakit_sync_progress` untuk melaporkan kesiapan tiket ke QA.
