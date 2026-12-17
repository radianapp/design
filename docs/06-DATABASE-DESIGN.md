# 06 — Local Storage & Data Design

| Metadata | Nilai |
| --- | --- |
| Version | 1.0 |
| Status | Reviewed |
| Date | 2026-12-15 |
| Owner | Rahadian Hadi |

## Entities (Penyimpanan Lokal)

Karena **Radian Design** adalah aplikasi *Local-First* tanpa database server cloud (sesuai D-03), seluruh data disimpan di mesin pengguna dengan pemisahan tegas antara **konfigurasi sensitif global** dan **data proyek Git**.

### 1. Global Config (`~/.config/radian-design/config.toml`)
Menyimpan preferensi pengguna dan kredensial BYOK (tidak pernah masuk ke folder proyek).
- `ai_provider`: string (`openai` | `anthropic` | `gemini` | `ollama`)
- `ai_model`: string (mis. nama model vision yang dipilih user)
- `ollama_base_url`: string (default `http://127.0.0.1:11434`)
- `api_key_ref`: string (disarankan membaca dari env var atau keyring OS; bila disimpan lokal, file diberi permission `0600`)
- `default_theme`: string (`light` | `dark`)

### 2. Local State & Recent History (`~/.local/share/radian-design/state.db` — SQLite ringan)
- **Tabel `recent_projects`**:
  - `id` (TEXT PK, UUID)
  - `name` (TEXT NOT NULL)
  - `root_path` (TEXT UNIQUE NOT NULL)
  - `design_md_path` (TEXT NOT NULL)
  - `last_opened_at` (DATETIME NOT NULL)
  - `lint_error_count` (INTEGER DEFAULT 0)
- **Tabel `extraction_cache`** (opsional, menyimpan hasil ekstraksi Pillow sementara agar tidak memproses ulang gambar yang sama):
  - `image_sha256` (TEXT PK)
  - `palette_json` (TEXT NOT NULL)
  - `created_at` (DATETIME NOT NULL)

### 3. Project Artifact (`<project_root>/DESIGN.md`)
Satu-satunya sumber kebenaran yang di-commit ke Git oleh pengguna, berisi YAML Design Tokens + Markdown Body.

## Relationships

```text
[Global config.toml] (1) --- dipakai saat ---> (N) [Image-to-DESIGN.md Session]
[SQLite state.db: recent_projects] (1) --- menunjuk path ---> (1) [<project_root>/DESIGN.md]
```

## Indexing Strategy

- `recent_projects(last_opened_at DESC)` untuk menampilkan 10 proyek terakhir di `SCR-01` dalam < 5 ms.
- `extraction_cache(image_sha256)` sebagai Primary Key untuk lookup O(1).

## Retention and Deletion

- **Gambar yang diunggah untuk ekstraksi:** Tidak disimpan permanen di database; diproses di memori/temp dir dan dihapus setelah sesi ekstraksi selesai (`extraction_cache` hanya menyimpan array warna hex, bukan gambar asli, dengan TTL 30 hari).
- **Penghapusan penuh:** Pengguna dapat menghapus riwayat dan cache lokal kapan saja dengan `radian-design cache clear` atau menghapus direktori `~/.local/share/radian-design/` dan `~/.config/radian-design/`.

## Migration Notes

- Skema SQLite lokal dikelola dengan versi `PRAGMA user_version` sederhana dan migrasi idempoten saat startup CLI, tanpa memerlukan ORM berat.
