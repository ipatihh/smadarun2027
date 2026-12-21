#!/bin/sh
# Buat ulang BIB KOSONGAN untuk studio cetak / template Studio BIB:
# hapus kosongan lama di keluaran/, lalu satu PDF + PNG 600 dpi per kategori.
# Pakai:  sh scripts/bib/kosong.sh
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
python3 "$DIR/mesin/bib.py" "$DIR/bib.json" --kosong "$DIR/keluaran" --png --dpi 600
