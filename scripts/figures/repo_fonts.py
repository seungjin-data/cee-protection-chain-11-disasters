"""Font and drawing environment of Figures 1-4.
use() makes matplotlib take Liberation Sans from the four files deposited in fonts/ (version 2.1.5, SIL Open Font License 1.1)
instead of any copy installed on the machine, after checking each file against its SHA-256. The deposited figure files were
drawn with these font files, matplotlib 3.11.2 (FreeType 2.14.3 built into the wheel) and the other packages of requirements.txt;
with them the figures are redrawn with the same appearance (SVG and TIFF files byte for byte on the platforms tested; PDF and PNG
bytes can depend on the platform's compression library, see README). A different font version or a matplotlib build with another
FreeType changes the glyph outlines or their rasterisation, and therefore the appearance checked by step 12.
report() prints these settings and whether they match the deposited ones."""
import os, sys, hashlib, platform
import matplotlib
import matplotlib.font_manager as fm

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTDIR = os.path.join(ROOT, 'fonts')
FONTS = {'LiberationSans-Regular.ttf': '4659bc0c58c5028dd488ec928d41d9265db43d9b669fc14ca8b0832daca7b144',
         'LiberationSans-Bold.ttf': '3973aa5054fb467dd5627245d3dc82e37bf16fe075756156a570455871351582',
         'LiberationSans-Italic.ttf': '830c5fa600505fb4c1a271b4271c53c44bae43f492b2a240d0e98a3a7a380121',
         'LiberationSans-BoldItalic.ttf': 'c80fa7f2ffa0e01d4d8dcd6a6d1e43eda665222d1b4db597dde1174c456006cf'}
REFERENCE = {'matplotlib': '3.11.2', 'freetype': '2.14.3', 'freetype_build': 'local'}

def _sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def use():
    for f, h in FONTS.items():
        p = os.path.join(FONTDIR, f)
        if not os.path.exists(p) or _sha(p) != h: sys.exit(f'font file missing or changed: fonts/{f}')
    fm.fontManager.ttflist = [e for e in fm.fontManager.ttflist if e.name != 'Liberation Sans']
    for f in FONTS: fm.fontManager.addfont(os.path.join(FONTDIR, f))
    for c in (getattr(fm.fontManager, '_findfont_cached', None), getattr(fm, '_get_font', None)):
        if hasattr(c, 'cache_clear'): c.cache_clear()

def report():
    from matplotlib import ft2font
    found = {}
    for w, s in (('normal', 'normal'), ('bold', 'normal'), ('normal', 'italic')):
        p = fm.findfont(fm.FontProperties(family='Liberation Sans', weight=w, style=s), fallback_to_default=False)
        found[f'{w}/{s}'] = (os.path.relpath(p, ROOT) if p.startswith(ROOT) else p, _sha(p))
    rows = [('python', platform.python_version(), ''), ('platform', platform.platform(), ''),
            ('matplotlib', matplotlib.__version__, REFERENCE['matplotlib']),
            ('freetype', ft2font.__freetype_version__, REFERENCE['freetype']),
            ('freetype_build', ft2font.__freetype_build_type__, REFERENCE['freetype_build'])]
    rows += [(f'font {k}', f'{p} {h[:16]}', 'deposited' if h in FONTS.values() else 'NOT the deposited file') for k, (p, h) in found.items()]
    ok = all(r[1] == r[2] for r in rows[2:5]) and all(h in FONTS.values() for p, h in found.values())
    for r in rows: print(*r, sep='\t')
    print('drawing environment matches the deposited figures' if ok else 'drawing environment differs from the deposited figures: pixels and bytes will differ')
    return ok

if __name__ == '__main__':
    use(); sys.exit(0 if report() else 1)
