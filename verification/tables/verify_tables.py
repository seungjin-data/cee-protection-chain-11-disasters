"""Checks of the table files against the manuscript and between formats.
Usage: python3 verify_tables.py <manuscript.docx> <dir with Table1/2 .docx and .pdf> <output csv>"""
import sys, os, csv, subprocess, hashlib, re
import numpy as np
from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from PIL import Image
from scipy import ndimage as nd
MS, D, OUTCSV = sys.argv[1:4]
md = Document(MS); items = list(md.element.body.iterchildren())
tpos = [i for i, e in enumerate(items) if e.tag.endswith('}tbl')]
res = []
def rec(item, a, b, ok=None): res.append([item, a, b, ('same' if a == b else 'DIFFERENT') if ok is None else ok])
def fill(c):
    tcPr = c._tc.tcPr; shd = tcPr.find(qn('w:shd')) if tcPr is not None else None
    return shd.get(qn('w:fill')) if shd is not None else ''
for k in (1, 2):
    mt = md.tables[k - 1]; title_m = Paragraph(items[tpos[k - 1] - 1], md).text; note_m = Paragraph(items[tpos[k - 1] + 1], md).text
    td = Document(os.path.join(D, f'Table{k}.docx')); tt = td.tables[0]
    rec(f'Table {k} title', title_m, td.paragraphs[0].text); rec(f'Table {k} note', note_m, td.paragraphs[-1].text)
    gm = [g.get(qn('w:w')) for g in mt._tbl.tblGrid.findall(qn('w:gridCol'))]; gt = [g.get(qn('w:w')) for g in tt._tbl.tblGrid.findall(qn('w:gridCol'))]
    rec(f'Table {k} column widths (twips)', ' '.join(gm), ' '.join(gt))
    nd_ = sf = ff = 0
    for i, (rm, rt) in enumerate(zip(mt.rows, tt.rows)):
        for j, (cm, ct) in enumerate(zip(rm.cells, rt.cells)):
            if cm.text != ct.text: res.append([f'Table {k} cell r{i}c{j} text', cm.text, ct.text, 'DIFFERENT']); nd_ += 1
            if fill(cm) != fill(ct): res.append([f'Table {k} cell r{i}c{j} tint', fill(cm), fill(ct), 'DIFFERENT']); ff += 1
            sizes = {r.font.size.pt for p in ct.paragraphs for r in p.runs}
            if sizes != {10.0}: res.append([f'Table {k} cell r{i}c{j} font size', '10', str(sizes), 'DIFFERENT']); sf += 1
    rec(f'Table {k} rows x columns', f'{len(mt.rows)} x {len(mt.columns)}', f'{len(tt.rows)} x {len(tt.columns)}')
    ncell = len(mt.rows) * len(mt.columns)
    rec(f'Table {k} cells: text identical to manuscript', str(ncell), str(ncell - nd_))
    rec(f'Table {k} cells: tint identical to manuscript', str(ncell), str(ncell - ff))
    rec(f'Table {k} cells: all runs 10 pt', str(ncell), str(ncell - sf))
    # vector PDF: words of the docx (title, cells, note) against the words extracted from the PDF
    words_doc = ' '.join([td.paragraphs[0].text] + [c.text for r in tt.rows for c in r.cells] + [td.paragraphs[-1].text]).split()
    pdf = os.path.join(D, f'Table{k}.pdf')
    words_pdf = subprocess.run(['pdftotext', '-raw', pdf, '-'], capture_output=True, text=True).stdout.split()
    from collections import Counter
    cd = Counter(words_doc)
    joined, i = [], 0                       # rejoin words that the PDF breaks at a line end after a hyphen or dash
    while i < len(words_pdf):
        w_ = words_pdf[i]
        if w_[-1] in '-–' and i + 1 < len(words_pdf) and cd.get(w_ + words_pdf[i + 1]):
            joined.append(w_ + words_pdf[i + 1]); i += 2
        else: joined.append(w_); i += 1
    cp = Counter(joined)
    # words broken at a line end with a hyphen or dash are rejoined before comparison
    missing = cd - cp; extra = cp - cd
    rec(f'Table {k} PDF text: words of the Word file found in the PDF', str(sum(cd.values())), str(sum(cd.values()) - sum(missing.values())),
        'same' if not missing else 'CHECK: ' + ' '.join(sorted(missing)) + ' | extra in PDF: ' + ' '.join(sorted(extra)))
    pages = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    rec(f'Table {k} PDF pages and size', '1 page, 792 x 612 pts (US Letter landscape)', re.search(r'Pages:\s+(\d+)', pages).group(1) + ' page, ' + re.search(r'Page size:\s+([\d.]+ x [\d.]+ pts)', pages).group(1) + ' (US Letter landscape)')
    fonts = subprocess.run(['pdffonts', pdf], capture_output=True, text=True).stdout.splitlines()[2:]
    rec(f'Table {k} PDF fonts embedded', 'all embedded', 'all embedded' if all(' yes ' in l for l in fonts) else 'NOT ALL', None)
    # raster: 600 dpi from the PDF by two different renderers (Poppler Splash, Poppler Cairo)
    base = os.path.join(D, f'Table{k}')
    subprocess.run(['pdftoppm', '-r', '600', '-png', '-singlefile', pdf, base + '_600dpi'], check=True)
    subprocess.run(['pdftocairo', '-r', '600', '-png', '-singlefile', pdf, base + '_cairo600'], check=True)
    im = Image.open(base + '_600dpi.png').convert('RGB'); im.save(base + '_600dpi.png', dpi=(600, 600)); im.save(base + '_600dpi.tif', dpi=(600, 600), compression='tiff_lzw')
    a = np.asarray(Image.open(base + '_600dpi.tif').convert('L')).astype(int); b = np.asarray(Image.open(base + '_cairo600.png').convert('L')).astype(int)
    h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1]); a, b = a[:h, :w], b[:h, :w]
    da, db = a < 128, b < 128
    fa, fb = nd.distance_transform_edt(~db), nd.distance_transform_edt(~da)
    n1, n2 = int((fa[da] > 2).sum()), int((fb[db] > 2).sum())
    rec(f'Table {k} raster TIFF (Poppler Splash) vs Poppler Cairo rendering of the PDF: dark pixels farther than 2 px', '0 and 0',
        f'{n1} and {n2} of {int(da.sum())}', 'same' if n1 == n2 == 0 else 'CHECK')
    px = [hashlib.sha256(Image.open(base + s).convert('RGB').tobytes()).hexdigest() for s in ('_600dpi.tif', '_600dpi.png')]
    rec(f'Table {k} TIFF and PNG pixel data', px[0], px[1])
    os.remove(base + '_cairo600.png')
with open(OUTCSV, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['check', 'expected / manuscript', 'table file', 'result']); w.writerows(res)
for r in res: print(r if len(str(r)) < 400 else [r[0], r[1][:60], r[2][:60], r[3]])
