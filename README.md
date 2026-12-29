# Chipword — Encrypt, Decrypt & Hash dengan Flask

Aplikasi web berbasis **Flask** untuk melakukan **enkripsi**, **dekripsi** (menggunakan *substitution cipher*), dan **hashing** teks secara interaktif melalui antarmuka web maupun REST API.

---

## Fitur Utama

### 1. Enkripsi & Dekripsi (Substitution Cipher)
- **Generate Key**: Membuat kunci substitusi acak untuk huruf `a–z` dan `A–Z` (otomatis dibuat saat halaman dimuat, atau manual lewat tombol **Generate Key**).
- **Case-Preserving**: Huruf besar dan huruf kecil dipertahankan; karakter selain huruf `A–Z` (angka, spasi, tanda baca) tidak diubah.
- **Key Preview**: Menampilkan pemetaan kunci secara langsung di sidebar.
- **Export & Import Key**: Simpan kunci ke file JSON (`substitution_key.json`) atau muat kembali kunci dari file `.json`.

### 2. Hashing
- Tidak memerlukan kunci (*one-way hash function*).
- Mendukung **12 algoritma hash** dari pustaka standar Python `hashlib`:
  - `md5`
  - `sha1`
  - `sha224`, `sha256` (default), `sha384`, `sha512`
  - `blake2b`, `blake2s`
  - `sha3_224`, `sha3_256`, `sha3_384`, `sha3_512`
- Menampilkan metode yang digunakan, panjang karakter hash, serta hasil hash dalam format heksadesimal.

### 3. Batasan Input
- Panjang maksimum teks input pada endpoint enkripsi, dekripsi, dan hashing adalah **1.000.000 karakter** (`MAX_TEXT_LENGTH = 1000000`).

---

## Struktur Proyek

```text
.
├── app.py                # Server Flask & endpoint API
├── templates/
│   └── index.html        # Antarmuka web (HTML, CSS, JavaScript)
└── README.md             # Dokumentasi proyek
```

---

## Cara Menjalankan

### Prasyarat
- Python 3.x
- Flask

### Instalasi & Menjalankan Server

1. **Aktifkan virtual environment** (jika menggunakan `venv` yang sudah ada) atau buat environment baru:
   - **Windows (PowerShell):**
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS:**
     ```bash
     source venv/bin/activate
     ```

2. **Install Flask** (jika belum terpasang):
   ```bash
   pip install flask
   ```

3. **Jalankan aplikasi:**
   ```bash
   python app.py
   ```

4. Buka browser dan akses `http://127.0.0.1:5000`.

---

## Dokumentasi API

| Method | Endpoint | Deskripsi | Body / Parameter |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Menampilkan halaman utama aplikasi web | - |
| `POST` | `/generate_key` | Menghasilkan kunci substitusi acak | - |
| `POST` | `/encrypt` | Mengenkripsi teks menggunakan kunci | `{"text": "...", "key": {...}}` |
| `POST` | `/decrypt` | Mendekripsi teks menggunakan kunci | `{"text": "...", "key": {...}}` |
| `POST` | `/export_key` | Mengunduh kunci sebagai `substitution_key.json` | `{"key": {...}}` |
| `POST` | `/hash` | Menghasilkan hash dari teks | `{"text": "...", "method": "sha256"}` |
| `GET` | `/hash/available` | Daftar algoritma hash beserta ukuran digest | - |
| `POST` | `/hash/compare` | Menghitung hash dengan beberapa algoritma sekaligus | `{"text": "...", "methods": ["sha256", "md5"]}` *(opsional)* |

### Contoh Request `/hash`
```bash
curl -X POST http://127.0.0.1:5000/hash \
  -H "Content-Type: application/json" \
  -d '{"text": "hello world", "method": "sha256"}'
```

### Contoh Request `/hash/compare`
```bash
curl -X POST http://127.0.0.1:5000/hash/compare \
  -H "Content-Type: application/json" \
  -d '{"text": "hello world", "methods": ["md5", "sha256", "sha512"]}'
```
