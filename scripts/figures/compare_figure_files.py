"""Compare two sets of figure files (for example the deposited files and a re-run) at three levels:
bytes (SHA-256), decoded content and appearance.
- PNG and TIFF: decoded RGB pixels, image size and resolution. Equal pixels with different bytes mean a different encoder
  (the deflate implementation in Pillow's PNG writer), not a different picture.
- PDF: every object with its dictionary and its stream decompressed (FlateDecode), so that a different deflate implementation,
  which changes the compressed bytes only, is told apart from a change of drawing, text, font subset or metadata; objects
  whose dictionaries or decompressed streams differ are listed. A stream's length may be written as an indirect object
  (/Length n 0 R) that holds only the number of compressed bytes. Such an object is treated as a difference of compression,
  not of content, only if, in both files, it is referenced as /Length by the same stream object, holds a single integer
  equal to the number of compressed bytes of that stream, and that stream's dictionary and decompressed data are identical;
  every other object must be identical. Other numeric objects are compared like any object.
- SVG: text, after which bytes are compared directly (SVG files are not compressed).
Usage: python3 compare_figure_files.py <directory A> <directory B> [output csv]"""
import os, sys, re, zlib, hashlib, csv
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

OBJ = re.compile(rb'(\d+)\s+0\s+obj\b')
STREAM_OR_END = re.compile(rb'stream(?:\r\n|\n|\r)|endobj')
LENGTH = re.compile(rb'/Length\s+(\d+)(\s+0\s+R)?')

def pdf_objects(p):
    """Objects of a PDF: n -> dict with 'dict' (dictionary, /Length value replaced by a marker), 'data' (SHA-256 of the
    decompressed stream, '' for objects without stream), 'len_ref' (object number of an indirect /Length or None),
    'raw_len' (number of compressed bytes of the stream) and 'body' (the object without stream)."""
    raw = open(p, 'rb').read(); objs = {}; i = 0
    while True:
        m = OBJ.search(raw, i)
        if not m: break
        n = int(m.group(1)); k = STREAM_OR_END.search(raw, m.end())
        if not k: break
        if k.group(0).startswith(b'endobj'):
            objs[n] = {'body': raw[m.end():k.start()].strip(), 'dict': None, 'data': '', 'len_ref': None, 'raw_len': None}
            i = k.end(); continue
        d = raw[m.end():k.start()]; start = k.end()
        lm = LENGTH.search(d)
        es = raw.find(b'endstream', start)
        objs[n] = {'dict': d, 'start': start, 'end': es, 'lm': lm, 'body': None}
        i = raw.find(b'endobj', es) + 6
    # resolve the lengths (an indirect /Length object usually follows its stream) and take the exact compressed bytes
    for n, o in objs.items():
        if o.get('body') is not None: continue
        lm = o.pop('lm'); start, es = o.pop('start'), o.pop('end')
        if lm and lm.group(2):
            ref = int(lm.group(1)); t = objs.get(ref, {}).get('body') or b''
            length = int(t) if re.fullmatch(rb'\d+', t) else None; o['len_ref'] = ref
        else:
            length = int(lm.group(1)) if lm else None; o['len_ref'] = None
        if length is not None and start + length <= es and not raw[start + length:es].strip():
            data = raw[start:start + length]
        else:  # declared length inconsistent with the file: keep the bytes up to endstream and record no length
            data = raw[start:es]; length = None
        o['raw_len'] = length
        if b'/FlateDecode' in o['dict']:
            try: data = zlib.decompress(data)
            except zlib.error: pass
        o['dict'] = LENGTH.sub(b'/Length _ R' if o['len_ref'] is not None else b'/Length _', o['dict']).strip()
        o['data'] = hashlib.sha256(data).hexdigest()
    info = re.search(rb'/Info\s+(\d+) 0 R', raw)
    return objs, (int(info.group(1)) if info else None)

def key(o):
    return (o['body'], o['dict'], o['data'], o['len_ref'])

def compression_length_only(n, oa, ob):
    """True if object n is, in both files, the indirect /Length of the same stream object, holds exactly the number of
    compressed bytes of that stream, and that stream is otherwise identical (dictionary and decompressed data)."""
    sa = [s for s, o in oa.items() if o['len_ref'] == n]; sb = [s for s, o in ob.items() if o['len_ref'] == n]
    if len(sa) != 1 or sa != sb: return False
    s = sa[0]; A, B = oa[s], ob[s]
    if A['dict'] != B['dict'] or A['data'] != B['data']: return False
    ta, tb = oa[n]['body'], ob[n]['body']
    if not (re.fullmatch(rb'\d+', ta or b'') and re.fullmatch(rb'\d+', tb or b'')): return False
    return int(ta) == A['raw_len'] and int(tb) == B['raw_len']

def compare(a, b):
    ext = a.rsplit('.', 1)[-1].lower()
    if sha(a) == sha(b): return 'bytes identical', ''
    if ext in ('png', 'tif', 'tiff'):
        ia, ib = Image.open(a), Image.open(b)
        if ia.size != ib.size: return 'DIFFERENT', f'size {ia.size} vs {ib.size}'
        same = ia.convert('RGB').tobytes() == ib.convert('RGB').tobytes()
        dpi = (ia.info.get('dpi'), ib.info.get('dpi'))
        return ('bytes differ; decoded RGB pixels identical' if same else 'DIFFERENT: decoded pixels differ'), f'dpi {dpi[0]} / {dpi[1]}'
    if ext == 'pdf':
        oa, ia_ = pdf_objects(a); ob, ib_ = pdf_objects(b)
        if set(oa) != set(ob): return 'DIFFERENT', f'objects {len(oa)} vs {len(ob)}'
        diff = [n for n in sorted(oa) if key(oa[n]) != key(ob[n])]
        lengths = [n for n in diff if compression_length_only(n, oa, ob)]
        diff = [n for n in diff if n not in lengths]
        if not diff:
            if lengths:
                return ('bytes differ; all objects and decompressed streams identical apart from indirect /Length objects '
                        'holding the compressed lengths'), f'{len(oa)} objects; compressed-length objects ' + ', '.join(map(str, lengths))
            return 'bytes differ; all objects and decompressed streams identical', f'{len(oa)} objects'
        only_info = diff == [ia_] if ia_ is not None else False
        return ('bytes differ; only the document information dictionary differs' if only_info else 'DIFFERENT: objects differ'), \
               'objects ' + ', '.join(map(str, diff[:20]))
    return 'DIFFERENT: bytes differ', ''

if __name__ == '__main__':
    A, B = sys.argv[1], sys.argv[2]; out = sys.argv[3] if len(sys.argv) > 3 else None
    rows = [['file', 'sha256 A', 'sha256 B', 'result', 'detail']]
    for f in sorted(os.listdir(A)):
        pa, pb = os.path.join(A, f), os.path.join(B, f)
        if not os.path.isfile(pa) or not f.lower().endswith(('.pdf', '.svg', '.png', '.tif', '.tiff')): continue
        if not os.path.exists(pb): rows.append([f, sha(pa)[:16], '', 'missing in B', '']); continue
        r, d = compare(pa, pb); rows.append([f, sha(pa)[:16], sha(pb)[:16], r, d])
    for r in rows[1:]: print(*r, sep='\t')
    if out:
        with open(out, 'w', newline='', encoding='utf-8') as fh: csv.writer(fh, lineterminator='\n').writerows(rows)
    sys.exit(0 if all(r[3] != 'missing in B' and not r[3].startswith('DIFFERENT') for r in rows[1:]) else 1)
