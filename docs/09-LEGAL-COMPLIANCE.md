# 09 — Legal and Compliance

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

*Catatan: Dokumen ini merupakan analisis awal manajemen risiko untuk proyek open source, bukan nasihat hukum formal.*

## Data Privacy

- **Zero Telemetry & Zero Cloud Storage:** Radian Design (CLI, Local Studio, dan Static Web Playground) tidak mengumpulkan analitik penggunaan, tidak memiliki akun pengguna, dan tidak menyimpan file `DESIGN.md` atau gambar pengguna di server mana pun.
- **Kredensial BYOK:** API key LLM pengguna disimpan secara lokal di mesin pengguna (`~/.config/radian-design/` atau environment variable). Gambar yang dianalisis di mode Image-to-`DESIGN.md` dikirim langsung dari perangkat pengguna ke penyedia AI pilihan pengguna (atau tetap di localhost jika memakai Ollama).

## Copyright and Terms

- **Lisensi Proyek:** Seluruh kode sumber **Radian Design** dirilis di bawah lisensi **MIT** yang permisif, selaras dengan ekosistem open source dan memudahkan integrasi ke proyek komersial maupun pribadi pengguna.
- **Kompatibilitas Spesifikasi `@google/design.md`:** Implementasi mengacu pada spesifikasi format terbuka `DESIGN.md` (Apache-2.0 / open specification dari Google Labs) dengan menyertakan atribusi yang sesuai pada dokumentasi.
- **Batas Hak Cipta pada Fitur Ekstraksi (Image-to-`DESIGN.md` & URL v0.2):**
  - Meniru persis identitas visual/merek dagang (*trade dress*) atau mengunduh aset berhak cipta (logo, ilustrasi, foto, font komersial berlisensi) milik pihak lain dapat melanggar hak cipta atau ketentuan layanan situs sumber.
  - **Mitigasi Teknis:** Radian Design hanya mengekstrak **abstraksi sistem desain** (kode warna hex/oklch, rasio proporsi area, skala ukuran, dan aturan tata letak umum), tidak mengekstrak file font komersial, logo, maupun aset media dari gambar/halaman sumber.
  - **Kewajiban Pengguna:** README dan dialog UI Image-to-`DESIGN.md` wajib mencantumkan pengingat bahwa pengguna bertanggung jawab memastikan mereka memiliki hak untuk menganalisis gambar referensi dan mematuhi lisensi font yang dipakai di proyek masing-masing.

## Regulatory Notes

- Proyek ini tidak memproses data pribadi terstruktur, transaksi pembayaran, data kesehatan, maupun data keuangan di v0.1–v0.2.

## Takedown and Audit Procedure

- **Repository & Static Playground:** Apabila terdapat klaim pelanggaran hak cipta atau lisensi pada contoh preset atau aset di repositori GitHub, maintainer menyediakan jalur pelaporan via GitHub Issues / email kontak di `SECURITY.md` & `README.md` untuk meninjau dan menghapus konten terdampak dalam waktu maksimal 7 hari kerja.
- **Audit Ketergantungan:** CI menjalankan pemeriksaan lisensi dependensi Python pihak ketiga secara berkala agar tetap kompatibel dengan lisensi MIT.
