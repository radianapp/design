# Scripts Operasional — Radian Design

Folder ini berisi skrip CLI wrapper untuk menjalankan **Radian Design** secara cepat tanpa mengetik `uv run radian-design ...` berulang kali.

## Daftar Skrip

| Skrip | Platform | Fungsi |
| --- | --- | --- |
| `scripts/design.ps1` & `scripts/design.cmd` | Windows (PowerShell / CMD) | Wrapper CLI utama (`design studio`, `design lint`, `design export`, `design cache clear`, `design test`, `design check`) |
| `scripts/design` | Linux / macOS (Bash) | Wrapper CLI utama untuk POSIX (`./scripts/design studio`, dll.) |
| `scripts/dev-local.ps1` & `scripts/dev-local.sh` | Windows / POSIX | Menjalankan Local Web Studio di `http://127.0.0.1:8420` |

## Cara Pemakaian

### Dari Root Repositori
```powershell
# Windows (PowerShell / CMD)
.\scripts\design studio
.\scripts\design lint DESIGN.md --fix
.\scripts\design export DESIGN.md --target dasa-ui --out-dir .\styles
.\scripts\design check
```

```bash
# Linux / macOS
./scripts/design studio
./scripts/design check
```

### Agar Bisa Dipanggil Langsung sebagai `design ...` dari Mana Saja
Tambahkan folder `scripts/` ke `PATH` sistem Anda (atau aktifkan di sesi PowerShell saat ini):

```powershell
$env:Path = "$PWD\scripts;$env:Path"
design studio
design --version
```
