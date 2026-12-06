# P2L / P2N Transformer

## Menyiapkan lingkungan (Windows PowerShell)

Jalankan perintah berikut dari folder `transformasi`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Jika PowerShell tidak mengizinkan aktivasi, jalankan interpreter venv secara
langsung tanpa mengubah execution policy:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\p2l_p2n_transformer.py
```

Pastikan `.env` berisi `NEO4J_URI`, `NEO4J_USERNAME`, dan `NEO4J_PASSWORD`.
Program membaca konfigurasi dari `transform_config.json` dan memulai dalam
mode preview (`"apply": false`). Ubah `"apply"` menjadi `true` hanya jika siap
menerapkan perubahan ke graph Neo4j.

## Menjalankan

Dengan venv aktif:

```powershell
python .\p2l_p2n_transformer.py
```
