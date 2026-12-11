"""Shared typesetting for Figs 3 and 4 (scripts/figures/fig3.py and fig4.py), the same rules as Figs 1 and 2:
183 mm width; Liberation Sans (Arial metrics) embedded in the PDF as TrueType subsets and used for all output files; all text
8 pt, panel labels bold lower case at the same size; thinnest lines 1 pt; colours of Fig. 1 (observed #0072B2, documented
non-execution #E69F00, unresolved #ECEFF1); every text line set on its own baseline; no time stamps in the files.
Paths are relative to the repository (scripts/common.py)."""
import sys, os, io, hashlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Circle, Rectangle
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from PIL import Image

# Start from matplotlib's own defaults (the matplotlibrc shipped with the package), so that settings of a particular
# installation or user configuration cannot change the output. Glyphs are rasterised without hinting, as in the vector PDF.
plt.rcParams.update({k: v for k, v in matplotlib.rc_params_from_file(os.path.join(matplotlib.get_data_path(), 'matplotlibrc'),
                     use_default_template=True).items() if k != 'backend'})
plt.rcParams.update({'text.hinting': 'no_hinting', 'text.hinting_factor': 8, 'figure.dpi': 100})
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'Helvetica'],
                     'pdf.fonttype': 42, 'ps.fonttype': 42, 'pdf.use14corefonts': False, 'svg.fonttype': 'none',
                     'hatch.linewidth': 1.0})

OBS = '#0072B2'; VER = '#E69F00'; UNR = '#ECEFF1'                     # colours of Fig. 1a
INK = '#1A1A1A'; LINE = '#4D4D4D'; STEP = '#2F4F6F'; BOX = '#F3F6F9'; OUT = '#5E5E5E'; REV = '#FFF8EC'; RET = '#7F8B97'
FS = 8.0                                     # all text 8 pt (CEE)
LW = 1.0                                     # thinnest line 1 pt (CEE)
W = 183                                      # width of Figs 1 and 2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import repo_fonts; repo_fonts.use()   # Liberation Sans from the deposited font files (fonts/), not from the machine
FPR = FontProperties(family='Liberation Sans'); FPB = FontProperties(family='Liberation Sans', weight='bold')
FPI = FontProperties(family='Liberation Sans', style='italic')
LINE_EM = (1484 + 425) / 2048                # Liberation Sans: height of 'l' plus depth of 'p' (top of a text block to its first
                                             # baseline, and line pitch before line spacing, as in matplotlib)
CAP_EM = 1409 / 2048                         # Liberation Sans cap height, used to centre text on a point
NBSP = ' '
WARN = []
DRAWN = []                                   # text drawn, written to results/s10_fig<k>_drawn_content.csv


def mm(pt): return pt * 25.4 / 72


def wmm(s, size=FS, fp=FPR): return mm(TextPath((0, 0), s, size=size, prop=fp).get_extents().width) if s.strip() else 0


def wrapmm(s, width, size=FS, fp=FPR):
    out = []
    for para in s.split('\n'):
        line_ = ''
        for wd in para.split(' '):
            t = (line_ + ' ' + wd) if line_ else wd
            if wmm(t, size, fp) <= width: line_ = t
            else: out.append(line_); line_ = wd
        out.append(line_)
    return out


def LH(n, size=FS, ls=1.18): return n * mm(size) * ls          # height reserved for n lines


class P:
    ax = None; oy = 0.0; record = False


def Y(y): return P.oy + y


def note(panel, s):
    if P.record: DRAWN.append((panel, s.replace('\n', ' ').replace(NBSP, ' ')))


def _fp(bold, italic): return FPB if bold else (FPI if italic else FPR)


def txt(x, y, s, size=FS, bold=False, ha='left', color=INK, width=None, ls=1.18, italic=False, maxy=None, panel=None):
    """Text block with its top at y; each line on its own baseline at a fixed pitch. Returns the bottom of the block."""
    fp = _fp(bold, italic)
    lines = wrapmm(s, width, size, fp) if width else s.split('\n')
    if width:
        for l in lines:
            if wmm(l, size, fp) > width + 0.05: WARN.append(('wide', l[:30]))
    for i, l in enumerate(lines):
        P.ax.text(x, Y(y) + mm(LINE_EM * size) * (1 + i * ls), l, fontsize=size, fontweight='bold' if bold else 'normal',
                  style='italic' if italic else 'normal', ha=ha, va='baseline', color=color)
    h = LH(len(lines), size, ls)
    if maxy is not None and y + h > maxy + 0.05: WARN.append((s[:34], round(y + h, 1), maxy))
    if panel: note(panel, s)
    return y + h


def ctext(x, yc, s, size=FS, bold=False, italic=False, color=INK, ha='center', ls=1.1, panel=None):
    """Text centred vertically on yc: the cap-height band of the block is centred, whatever the glyphs."""
    lines = s.split('\n'); pitch = mm(LINE_EM * size) * ls; cap = mm(CAP_EM * size)
    b0 = yc - (len(lines) - 1) * pitch / 2 + cap / 2
    for i, l in enumerate(lines):
        P.ax.text(x, Y(b0 + i * pitch), l, fontsize=size, fontweight='bold' if bold else 'normal',
                  style='italic' if italic else 'normal', ha=ha, va='baseline', color=color)
    if panel: note(panel, s)


def rbox(x, y, w, h, fc=BOX, ec=LINE, lw=LW, ls='-', r=1.0):
    P.ax.add_patch(FancyBboxPatch((x, Y(y)), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw, ls=ls))


def arrow(x1, y1, x2, y2, c=LINE, lw=LW, ls='-'):
    P.ax.annotate('', xy=(x2, Y(y2)), xytext=(x1, Y(y1)),
                  arrowprops=dict(arrowstyle='-|>', lw=lw, color=c, ls=ls, mutation_scale=7, shrinkA=0, shrinkB=0))


def line(xs, ys, ls='-', lw=LW, c=LINE): P.ax.plot(xs, [Y(v) for v in ys], color=c, lw=lw, ls=ls, solid_capstyle='butt')


def outtag(x, y, s, ha='right', panel=None): return txt(x, y, s, FS, ha=ha, color=OUT, italic=True, panel=panel)


def chip(x, y, w, h, fc, t, tc=INK, bold=True, panel=None):
    P.ax.add_patch(Rectangle((x, Y(y)), w, h, fc=fc, ec=LINE, lw=LW))
    ctext(x + w / 2, y + h / 2, t, FS, bold=bold, color=tc, panel=panel)


def plabel(x, y, l, title=None, panel=None):
    txt(x, y, l, FS, True)
    if title: txt(x + 4.2, y, title, FS, True, panel=panel)


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def render(k, draw):
    """draw(dry) lays out the figure and returns its height in mm; a dry pass sizes the page."""
    f = plt.figure(figsize=(W / 25.4, 1)); P.ax = f.add_axes([0, 0, 1, 1]); P.oy = 0; P.record = False
    H = draw() + 1.0; plt.close(f); WARN.clear(); DRAWN.clear()
    fig = plt.figure(figsize=(W / 25.4, H / 25.4)); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis('off'); P.ax = ax; P.oy = 0.4; P.record = True
    draw()
    plt.rcParams['svg.hashsalt'] = f'fig{k}'
    out = os.path.join(common.FIGURES, f'Fig{k}')
    me = f'scripts/figures/fig{k}.py'
    fig.savefig(out + '.pdf', format='pdf', facecolor='white', metadata={'CreationDate': None, 'Creator': me})
    fig.savefig(out + '.svg', format='svg', facecolor='white', metadata={'Date': None, 'Creator': me})
    buf = io.BytesIO(); fig.savefig(buf, format='png', dpi=600, facecolor='white'); buf.seek(0)
    im = Image.open(buf).convert('RGB')
    im.save(out + '_600dpi.png', dpi=(600, 600)); im.save(out + '_600dpi.tif', dpi=(600, 600), compression='tiff_lzw')
    plt.close(fig)
    csvp = os.path.join(common.RESULTS, f's10_fig{k}_drawn_content.csv')
    common.write_csv(csvp, ['panel', 'text_drawn'], DRAWN)
    print(f'Fig. {k}: canvas {W} x {H:.1f} mm; overflow {WARN}')
    for fn in (f'Fig{k}.pdf', f'Fig{k}.svg', f'Fig{k}_600dpi.png', f'Fig{k}_600dpi.tif'): print(fn, sha(os.path.join(common.FIGURES, fn)))
    print(os.path.basename(csvp), sha(csvp))
    return H
