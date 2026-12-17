---
name: rakit-uat
description: Menyusun dokumen UAT Acceptance Test Plan dan skenario Playwright E2E.
---

# /rakit-uat — User Acceptance Test (UAT)
1. Buat dokumen skenario acceptance di `docs/uat/<fitur>.md`.
2. Tulis skenario E2E pada direktori proyek target sesuai `e2e_dir` di `rakit.yaml`
   (mis. `tests/e2e/test_<fitur>.py` atau `e2e/<fitur>.spec.ts`).
3. Pastikan bukti uji/video H.264 `.mp4` (jika tersedia) dikirim ke API RAKIT.
