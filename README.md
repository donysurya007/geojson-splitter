# Peta Border Wilayah Indonesia (GeoJSON)

Kumpulan data batas wilayah administratif Indonesia (83,322 desa) dalam format GeoJSON.

## Fitur Baru: GeoJSON Splitter GUI
Sekarang tersedia aplikasi desktop untuk membagi (split) file GeoJSON besar menjadi file-file kecil berdasarkan:
- Provinsi
- Kabupaten/Kota
- Kecamatan
- Desa/Kelurahan

### Cara Menggunakan GUI:
1. Masuk ke folder `dist/`.
2. Jalankan `GeoJSON_Splitter.exe`.
3. Pilih file `indonesia_villages_border.geojson` (unzip dulu jika masih .zip).
4. Pilih level pembagian yang diinginkan.
5. Klik **Split**. Hasil akan muncul di folder `output/`.

---

## Cara Parsing Manual (Python/Pandas)
Jika ingin mengolah data utama secara manual:
1. Unzip `indonesia_villages_border.geojson.zip`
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



