# P2L / P2N Transformer

## Menyiapkan lingkungan (Windows PowerShell)

Jalankan perintah berikut dari folder `source code`:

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

Program membaca konfigurasi dari `transform_config.json`.
Periksa nilai `apply` sebelum menjalankan program:
- `false`: Preview, tidak menerapkan perubahan ke graph.
- `true`: Apply, menerapkan perubahan ke graph Neo4j.

## Menjalankan

Dengan venv aktif:

```powershell
python .\p2l_p2n_transformer.py
```
