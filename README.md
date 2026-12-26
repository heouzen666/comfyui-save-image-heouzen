# Save Image Heouzen

Custom ComfyUI node (`SaveImageHeouzen`) untuk menyimpan gambar dalam format **JPG**, **JPEG**, atau **PNG** dengan kontrol kompresi manual dan penyematan metadata workflow otomatis.

- **Display Name:** `Save Image Heouzen`
- **Class Name:** `SaveImageHeouzen`
- **Category:** `image/save`
- **Output:** Menyimpan file ke folder output ComfyUI dan menampilkannya di UI (`OUTPUT_NODE = True`).

## Penjelasan Setiap Opsi (Node Inputs)

| Opsi | Tipe | Default | Rentang / Pilihan | Penjelasan |
| :--- | :--- | :--- | :--- | :--- |
| `images` | `IMAGE` | *(wajib)* | — | Input tensor gambar dari node sebelumnya (mis. `VAE Decode`). |
| `filename_prefix` | `STRING` | `Heouzen` | Teks bebas | Awalan nama file output. Hasil akhirnya otomatis diberi nomor urut 5 digit, contoh: `Heouzen_00001.jpg`. Bisa juga pakai subfolder seperti `folder/Heouzen`. |
| `format` | `LIST` | `jpg` | `jpg`, `jpeg`, `png` | Format file gambar yang disimpan. Jika `jpg` atau `jpeg`, mode gambar otomatis dikonversi ke `RGB`. |
| `jpg_quality` | `INT` | `95` | `1` – `100` (step `1`) | Kualitas kompresi **khusus untuk `jpg`/`jpeg`**. Semakin tinggi angkanya, semakin tajam gambarnya dan semakin besar ukuran filenya. Diabaikan saat memilih `png`. |
| `png_compress_level` | `INT` | `4` | `0` – `9` (step `1`) | Tingkat kompresi **khusus untuk `png`** (lossless). `0` = tanpa kompresi (paling cepat, file paling besar), `9` = kompresi maksimal (lebih lambat, file lebih kecil). Tidak menurunkan kualitas gambar dan diabaikan saat memilih `jpg`/`jpeg`. |
| `subsampling` | `LIST` | `4:4:4` | `4:4:4`, `4:2:2`, `4:2:0` | Chroma subsampling **khusus untuk `jpg`/`jpeg`** (mapped ke nilai Pillow `0`, `1`, `2`): **`4:4:4`** (`0`) = tanpa pengurangan detail warna (paling tajam), **`4:2:2`** (`1`) = kompresi warna horizontal sedang, **`4:2:0`** (`2`) = kompresi warna paling hemat ukuran file (standar JPEG umum). |
| `optimize` | `BOOLEAN` | `True` | `True` / `False` | Mengaktifkan optimasi encoder Pillow saat menyimpan file agar ukuran file lebih kecil (sedikit menambah waktu simpan, tidak mengubah kualitas visual). Berlaku untuk `jpg`, `jpeg`, maupun `png`. |

*(Input tersembunyi `prompt` dan `extra_pnginfo` diambil otomatis dari ComfyUI untuk menyematkan metadata workflow.)*

## Cara Kerja Metadata Otomatis
- **JPG / JPEG:** Menyimpan `prompt` dan `extra_pnginfo` sebagai JSON ke dalam EXIF (`UserComment` dengan prefix standar `ASCII\x00\x00\x00`, `ImageDescription` hingga 2000 karakter, dan tag `Software` berisi `ComfyUI - Save Image Heouzen`). Jika `piexif` terinstall, EXIF dibangun via `piexif`; jika tidak, otomatis fallback ke `Image.getexif()` bawaan Pillow.
- **PNG:** Menyimpan `prompt` serta setiap key di `extra_pnginfo` sebagai `PngInfo` text chunk sehingga workflow tetap bisa di-drag & drop kembali ke ComfyUI.

## Installation

```bash
cd ComfyUI/custom_nodes
git clone [https://github.com/heouzen666/comfyui-save-image-heouzen.git](https://github.com/heouzen666/comfyui-save-image-heouzen.git) save_image_heouzen
