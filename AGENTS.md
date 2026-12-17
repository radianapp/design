# AGENTS.md — Kontrak Eksekusi Proyek radian-design

## 0. Protokol Wajib Awal Sesi AI/LLM (Periksa RAKIT Terlebih Dahulu)
Setiap kali agen AI/LLM memulai sesi di repositori ini, kamu DIWAJIBKAN:
1. **Eksekusi Riil (Bukan Simulasi)**: DILARANG KERAS hanya menampilkan atau mensimulasikan output teks/markdown di obrolan chat! Agen WAJIB mengeksekusi tool MCP (`rakit_claim_ticket`, `rakit_sync_progress`, dll.) atau menjalankan perintah terminal secara nyata ke peladen RAKIT.
2. **Autentikasi Token RAKIT**: Gunakan environment variable `RAKIT_API_TOKEN` atau header `Authorization: Token <TOKEN>`. Token aktif dapat dilihat di menu Profil & Token Web Console RAKIT (`/accounts/profile/`).
3. **Cari Tiket READY**: Jalankan `rakit next` di terminal atau panggil tool MCP `rakit_list_ready_tickets` untuk mengambil tiket `READY` dari Web Console (`rakit next --claim` langsung mengklaim yang teratas).
4. **Klaim Tiket Sebelum Koding**: DILARANG mengubah berkas tanpa tiket aktif! Jalankan `rakit start <KEY>` atau panggil tool MCP `rakit_claim_ticket`.
5. **Disiplin TDD**: Setiap modifikasi fungsi wajib disertai Unit Test yang sesuai.
6. **Sinkronisasi Progres (Wajib Detail & Lengkap)**: Centang to-do `[x]` pada `TASKS.md`, lalu jalankan `rakit sync --note "..."` **sebelum** `rakit verify` agar seluruh rincian tercatat permanen di Kronologi Jejak Audit Web Console RAKIT. Catatan `--note` **dilarang** hanya berupa judul singkat; wajib memuat:
   - **Ringkasan Masalah / Temuan**: Akar masalah atau hasil audit kode.
   - **Daftar File & Perubahan**: Path file yang diubah/ditambahkan beserta ringkasan perbaikannya.
   - **Hasil Pengujian**: Perintah test yang dijalankan secara riil beserta jumlah lulus/gagal.
   - **Catatan / Batasan**: Hal di luar cakupan atau perhatian khusus untuk QA/UAT.
7. **Ambiguitas / Keraguan**: Jangan berasumsi — panggil tool MCP `rakit_ask_human` atau laporkan via `rakit sync --note` agar dijawab pengembang di Web Console.
8. **Verifikasi Akhir & Lampiran Ringkasan Hasil AI (SOP Wajib)**: Setelah kode selesai & tes lulus, tulis ringkasan hasil lengkap (perubahan berkas, hasil lint & tes riil, catatan QA/UAT) ke `.rakit/ringkasan/<kategori>/ringkasan-<KEY>.txt` (`work/`, `qa/`, atau `other/`), kirim via `rakit sync --note-file .rakit/ringkasan/<kategori>/ringkasan-<KEY>.txt`, lalu jalankan `rakit verify --evidence-file .rakit/ringkasan/<kategori>/ringkasan-<KEY>.txt` menuju Gerbang G2 (QA & UAT Review) agar ringkasan langsung terlampir pada tiket di Web Console dan Mobile.
   - **Bukti Visual (bila ada layar nyata)**: tiket UI wajib diusahakan punya tangkapan layar (PNG) atau rekaman Playwright dari halaman yang benar-benar dijalankan (mis. hasil registrasi akun). Simpan ke folder `RAKIT_EVIDENCE_DIR` (atur `verification.evidence_dir` di `rakit.yaml`, mis. `test-results/{ticket}`); `rakit verify` mengunggahnya otomatis. Tiket tanpa layar (konfigurasi, CI, CLI, backend, init server) cukup memakai log asli `rakit verify` (keluaran dan exit code); tidak perlu gambar. DILARANG membuat, merender, atau mengarang gambar dari teks atau mockup; hanya tangkapan layar asli yang boleh diunggah. Bila tiket UI tidak bisa direkam, tulis alasannya di `rakit sync --note` ("Bukti visual: tidak ada karena ...").
9. **Changelog**: Setiap commit yang mengubah perilaku, antarmuka, atau dokumentasi WAJIB menambah satu butir di bagian `## Belum Dirilis` pada `CHANGELOG.md` di commit yang sama (tidak menunggu rilis). Saat rilis, pindahkan butir itu ke judul versinya dengan susunan Bab = Major, Sub-bab = Minor, judul = Patch. Versi HTML yang mudah dicari dibangun dengan `rakit changelog html` (docs/changelog.html).

## 1. Identitas Proyek
- **Slug RAKIT**: `radian-design`
- **Mesin Notebook**: `ether-0d3e22`

## 2. Modul Terdeteksi (Keranjang 1 Smart Scan)
- `apps/core` (Modul Inti)

## 3. Aturan Keamanan Ketat
1. Dilarang keras membaca, memodifikasi, atau mengirim berkas rahasia `.env*`, `*.pem`, `*.key`, dan folder `secrets/`.

## 4. Bekerja Paralel dengan Agen Lain (Multi-Agen)
Beberapa agen bisa mengerjakan proyek ini bersamaan bila opsi **Agen paralel maksimum** di Edit Proyek Web Console bukan 1. Bila kamu agen tunggal, abaikan bagian ini.
1. **Satu agen, satu tiket, satu folder kerja.** Jangan berbagi folder dengan agen lain. Dari folder utama jalankan `rakit next --claim --worktree`: perintah ini mengklaim tiket READY teratas dan membuat git worktree terisolasi (cabang `rakit/<kunci>`). Lanjutkan bekerja di folder worktree itu.
2. **Hanya sentuh tiketmu.** Jangan mengubah, mengklaim, atau menyinkronkan tiket yang dipegang agen lain, dan jangan mengedit berkas di worktree agen lain.
3. **Tabrakan klaim (409).** Bila klaim ditolak karena tiket sudah dipegang agen lain, jangan dipaksa atau diulang: jalankan `rakit next --claim --worktree` lagi untuk tiket lain. Bila ditolak dengan `PARALLEL_LIMIT_REACHED`, berhenti dan laporkan lewat `rakit sync --note "..."`; batasnya dinaikkan pemilik proyek, bukan dilewati.
4. **Jaga lease tetap hidup.** Lease kedaluwarsa bila tidak ada detak. Kerja panjang tanpa `rakit sync` perlu `rakit heartbeat` berkala, atau tiketmu bisa diklaim agen lain.
5. **Lease dicabut paksa.** Bila server menolak perintahmu dengan kode lease (mis. `LEASE_NOT_HELD` atau `LEASE_HOLDER_CHANGED`), tiket sudah dicabut atau berpindah: berhenti, jangan commit lagi untuk tiket itu, dan tanyakan pengembang lewat `rakit_ask_human`.
6. **Gabung lewat PR.** Hasil tiap worktree digabung lewat cabangnya sendiri; jangan memaksa push ke cabang utama atau cabang agen lain.

