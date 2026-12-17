---
name: rakit-new-task
description: Formulasi tiket baru berformat GWT, tentukan allowed_paths, & daftar ke backlog.
---

# /rakit-new-task — Buat Tiket Baru
1. Tentukan sejak awal bersama pengguna:
   - **Kategori Alur** (mis. `Manajemen Aset`, `Auth & Login`, `Inti Sistem`),
   - **Story Points** (mis. `3` atau `5`), **Allowed Paths**, **Given-When-Then**, dan **Cakupan**.
2. Tambahkan butir `- [ ]` terstruktur ke `TASKS.md` dengan format metadata berikut
   agar langsung terbaca oleh `rakit scan --persist`:
   - `- **Kategori:** <Kategori Alur>`
   - `- **Story Points:** <angka>`
   - `- **Allowed Paths:** <daftar folder/berkas dipisah koma>`
   - `- **Given-When-Then (GWT):**` (`- **Given:**`, `- **When:**`, `- **Then:**`)
   - `- **Cakupan:** <rincian poin pekerjaan & unit test>`
3. Jalankan `rakit scan --persist` untuk mendaftarkan tiket lengkap ke BACKLOG Web Console.
