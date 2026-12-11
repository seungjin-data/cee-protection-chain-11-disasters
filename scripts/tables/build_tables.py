#!/usr/bin/env python3
"""Tables 1 and 2 as submitted files: Word (editable), vector PDF and 600 dpi RGB PNG and TIFF.
Steps: make_tables.py writes tables/Table1.docx and Table2.docx from tables/Table1_reproduced.csv and Table2_reproduced.csv
(run scripts/run_all.py first); LibreOffice converts each Word file to PDF; pdf_tables.py removes the creation date, XMP
metadata, document checksum and random document ID; pdftoppm renders each PDF at 600 dpi, saved as RGB PNG and LZW TIFF.
Requires python-docx and pikepdf (requirements-tables.txt), LibreOffice and pdftoppm (Poppler). The files deposited in tables/
were made with LibreOffice 24.2.7.2 and pdftoppm 24.02.0; other versions give the same Word files but may lay out the PDF and
raster files differently.
Usage (from the repository root): python3 scripts/tables/build_tables.py [output directory, default: tables]"""
import os, sys, shutil, subprocess, tempfile, hashlib
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'tables')
os.makedirs(OUT, exist_ok=True)
subprocess.run([sys.executable, os.path.join(HERE, 'make_tables.py'), ROOT, OUT], check=True)
soffice = shutil.which('soffice') or shutil.which('libreoffice')
if not soffice: sys.exit('LibreOffice (soffice) not found: the Word files are written; PDF and raster files are not')
with tempfile.TemporaryDirectory() as tmp:
    profile = 'file://' + os.path.join(tmp, 'profile')
    for k in (1, 2):
        subprocess.run([soffice, f'-env:UserInstallation={profile}', '--headless', '--convert-to', 'pdf', '--outdir', tmp,
                        os.path.join(OUT, f'Table{k}.docx')], check=True, capture_output=True)
        subprocess.run([sys.executable, os.path.join(HERE, 'pdf_tables.py'), os.path.join(tmp, f'Table{k}.pdf'),
                        os.path.join(OUT, f'Table{k}.pdf')], check=True)
        base = os.path.join(tmp, f'Table{k}')
        subprocess.run(['pdftoppm', '-r', '600', '-png', '-singlefile', os.path.join(OUT, f'Table{k}.pdf'), base + '_600dpi'], check=True)
        im = Image.open(base + '_600dpi.png').convert('RGB')
        im.save(os.path.join(OUT, f'Table{k}_600dpi.png'), dpi=(600, 600))
        im.save(os.path.join(OUT, f'Table{k}_600dpi.tif'), dpi=(600, 600), compression='tiff_lzw')
for f in sorted(os.listdir(OUT)):
    if f.startswith('Table') and f.split('.')[-1] in ('docx', 'pdf', 'png', 'tif'):
        p = os.path.join(OUT, f); h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        px = hashlib.sha256(Image.open(p).convert('RGB').tobytes()).hexdigest() if f.endswith(('.png', '.tif')) else ''
        print(f'{h}  {f}' + (f'  (decoded RGB pixels {px})' if px else ''))
