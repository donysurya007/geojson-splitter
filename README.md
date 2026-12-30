# Splitter Peta Border Wilayah Indonesia (GeoJSON)

Aplikasi untuk membagi data batas wilayah administratif Indonesia (83,322 desa) dalam format GeoJSON. File data dan `.exe` tidak disertakan di repositori ini.

## Fitur Baru: GeoJSON Splitter GUI
Sekarang tersedia aplikasi desktop untuk membagi (split) file GeoJSON besar menjadi file-file kecil berdasarkan:
- Provinsi
- Kabupaten/Kota
- Kecamatan
- Desa/Kelurahan

### Cara Menggunakan GUI:
1. Unduh `indonesia_villages_border.geojson.zip` dari [repositori sumber data](https://github.com/pararawendy/border-desa-indonesia-geojson), lalu unzip.
2. Jalankan `python geojson_splitter.py` (butuh Python 3 dengan Tkinter), atau build `.exe` sendiri dengan langkah di bawah.
3. Pilih file `indonesia_villages_border.geojson`.
4. Klik **Load** untuk memproses data.
5. Gunakan filter untuk memilih wilayah atau biarkan kosong untuk split semua.
6. Klik **Split**. Hasil akan muncul di folder `output/`.

### Cara Build (.exe) Sendiri:
Jika ingin melakukan modifikasi pada script `geojson_splitter.py` dan mem-build ulang:
1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Jalankan perintah build:
   ```bash
   pyinstaller --onefile --noconsole --name "GeoJSON_Splitter" geojson_splitter.py
   ```
3. File `.exe` baru akan muncul di folder `dist/`.

---

## Cara Parsing Manual (Python/Pandas)
Jika ingin mengolah data utama secara manual:
1. Unduh `indonesia_villages_border.geojson.zip` dari [repositori sumber data](https://github.com/pararawendy/border-desa-indonesia-geojson), lalu unzip.
2. Gunakan script berikut:

```python
import pandas as pd
import json

# Load data
with open('indonesia_villages_border.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Create DataFrame
df = pd.DataFrame(data)
# Kolom: province, district, sub_district, village, border
```

## Struktur Data
- `province`: Nama Provinsi
- `district`: Nama Kabupaten/Kota
- `sub_district`: Nama Kecamatan
- `village`: Nama Desa/Kelurahan
- `border`: Array koordinat [longitude, latitude]

## Sumber Data

- [Portal GIS Dukcapil](http://gis.dukcapil.kemendagri.go.id/)
- [Data geojson indonesia dari Bro Pararawendy](https://github.com/pararawendy/border-desa-indonesia-geojson)



