---
name: rakit-release
description: Checklist Gerbang G3 (Rilis Produksi), bump SemVer, CHANGELOG, & artefak.
---

# /rakit-release — Gerbang G3 & Rilis Produksi
1. Periksa kelulusan seluruh tiket dan audit keamanan.
2. Naikkan versi SemVer di `pyproject.toml` dan `pubspec.yaml`.
3. Pindahkan butir `## Belum Dirilis` di `CHANGELOG.md` ke judul versi baru
   (Bab = Major, Sub-bab = Minor, judul = Patch), jalankan `rakit changelog html` untuk
   memperbarui `docs/changelog.html`, lalu verifikasi artefak rilis.
