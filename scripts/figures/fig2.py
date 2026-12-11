#!/usr/bin/env python3
"""Fig. 2 (183 mm wide, as Fig. 1), the figure file submitted with the revision: event selection (a), evidence collection (b)
and recording in the frozen 14-field schema (c). Panels a and b are schematic summaries of the selection steps and evidence rules
described in the Methods and the frozen codebook. The number of events and their year range in panel a are counted from
data/revised_v1.1.0/04_protection_chain_matrix_v1.1.0.csv, and the two records of panel c are read from the corrected Ahr
evidence matrix data/revised_v1.1.0/03_ahr_evidence_matrix_v1.1.0.csv (Supplementary Data 3) with field names and values as
deposited. Wording, colours and panel structure are those of the earlier Fig. 2 script (scripts/figures/figs_2_3_4.py, now
removed), except the texts of selection steps 2 and 3 in panel a, which follow the Methods: step 2, major
disasters of different hazard types purposively selected in jurisdictions with operating early-warning arrangements and
official event-time records; step 3, each event analysed individually under the frozen evidence rules.
Typesetting of the revision: Liberation Sans (Arial metrics) embedded in the PDF as TrueType subsets and used for all four
files; text 8 pt, panel labels at the same size; width 183 mm (selection steps 50, 61 and 40 mm wide, previously 54, 54 and 40 mm, so that the
step texts fit in four lines; panels b and c widened by 1.5 mm each); panels b and c end on one bottom line, the vertical space that panel c needs beyond panel b being distributed
over the spaces of panel b; thinnest lines 1 pt; year range with an en dash; the double space after the step numbers of panel a
set with a no-break space, so that SVG renderers do not collapse it; each text line set on its own baseline at a fixed pitch,
so that the cells of a row in panel c share one baseline; more space around 'not resolved' and 'resolved at any route' in
panel b and below the column headers of panel c.
Paths are relative to the repository (scripts/common.py). No time stamps are written, so the outputs are byte-identical on
re-run with the same package versions and font.
Usage: python3 scripts/figures/fig2.py
Writes figures/Fig2.pdf, Fig2.svg, Fig2_600dpi.png, Fig2_600dpi.tif (RGB, 600 dpi, LZW) and results/s10_fig2_drawn_content.csv."""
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
# installation or user configuration cannot change the output; then the settings of this figure. Glyphs are rasterised
# without hinting, as in the vector PDF.
plt.rcParams.update({k: v for k, v in matplotlib.rc_params_from_file(os.path.join(matplotlib.get_data_path(), 'matplotlibrc'),
                     use_default_template=True).items() if k != 'backend'})
plt.rcParams.update({'text.hinting': 'no_hinting', 'text.hinting_factor': 8, 'figure.dpi': 100})
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'Helvetica'],
                     'pdf.fonttype': 42, 'ps.fonttype': 42, 'pdf.use14corefonts': False, 'svg.fonttype': 'none',
                     'svg.hashsalt': 'fig2'})
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import repo_fonts; repo_fonts.use()   # Liberation Sans from the deposited font files (fonts/), not from the machine

OBS = '#0072B2'; UNR = '#ECEFF1'; INK = '#1A1A1A'; LINE = '#4D4D4D'; STEP = '#2F4F6F'; BOX = '#F3F6F9'; OUT = '#5E5E5E'
FT, FB, FS, FY = 8.0, 8.0, 8.0, 8.0          # all text 8 pt (CEE)
FL = 8.0                                     # panel labels: bold lower case, same size as the other text (CEE)
LW = 1.0                                     # thinnest line 1 pt (CEE)
W = 183                                      # same width as Fig. 1 (183 mm)
FPR = FontProperties(family='Liberation Sans'); FPB = FontProperties(family='Liberation Sans', weight='bold')
FPI = FontProperties(family='Liberation Sans', style='italic')
LINE_EM = (1484 + 425) / 2048                # Liberation Sans (2048 units per em): height of 'l' plus depth of 'p'. As in matplotlib,
                                             # this is the distance from the top of a text block to its first baseline and the line
                                             # pitch before line spacing
WARN = []
DRAWN = []                                   # text drawn in the figure, written to results/s10_fig2_drawn_content.csv


def wmm(s, size, fp=FPR): return TextPath((0, 0), s, size=size, prop=fp).get_extents().width * 25.4 / 72 if s.strip() else 0


def wrapmm(s, width, size, fp=FPR):
    out = []
    for para in s.split('\n'):
        line = ''
        toks = []
        for wd in para.split(' '):
            if wmm(wd, size, fp) > width and '_' in wd:
                parts = wd.split('_'); toks += [p + '_' for p in parts[:-1]] + [parts[-1]]
            else: toks.append(wd)
        for wd in toks:
            glue = '' if line.endswith('_') else ' '
            t = (line + glue + wd) if line else wd
            if wmm(t, size, fp) <= width: line = t
            else: out.append(line); line = wd
        out.append(line)
    return out


class P:
    ax = None; oy = 0.0; record = False


def Y(y): return P.oy + y


def note(panel, s):
    if P.record: DRAWN.append((panel, s.replace('\n', ' ').replace('\u00a0', ' ')))


def asc_mm(size): return LINE_EM * size * 25.4 / 72


def txt(x, y, s, size=FB, bold=False, ha='left', color=INK, width=None, ls=1.18, italic=False, maxy=None):
    # y is the top of the text block; every line is set on its own baseline at a fixed pitch, so that lines and table cells
    # with taller glyphs (|, capitals) stay on the same baseline as their neighbours
    fp = FPB if bold else (FPI if italic else FPR)
    lines = wrapmm(s, width, size, fp) if width else s.split('\n')
    if width:
        for l in lines:
            if wmm(l, size, fp) > width + 0.05: WARN.append(('wide', l[:30]))
    for i, l in enumerate(lines):
        P.ax.text(x, Y(y) + asc_mm(size) + i * ls * LINE_EM * size * 25.4 / 72, l, fontsize=size, fontweight='bold' if bold else 'normal',
                  style='italic' if italic else 'normal', ha=ha, va='baseline', color=color)
    h = len(lines) * size * ls * 25.4 / 72
    if maxy is not None and y + h > maxy + 0.05: WARN.append((s[:34], round(y + h, 1), maxy))
    return y + h


def rbox(x, y, w, h, fc=BOX, ec=LINE, lw=LW, ls='-', r=1.0):
    P.ax.add_patch(FancyBboxPatch((x, Y(y)), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw, ls=ls))


def arrow(x1, y1, x2, y2, c=LINE, lw=LW, ls='-'):
    P.ax.annotate('', xy=(x2, Y(y2)), xytext=(x1, Y(y1)), arrowprops=dict(arrowstyle='-|>', lw=lw, color=c, ls=ls, mutation_scale=7, shrinkA=0, shrinkB=0))


def line(xs, ys, ls='-', lw=LW, c=LINE): P.ax.plot(xs, [Y(v) for v in ys], color=c, lw=lw, ls=ls, solid_capstyle='butt')


def outtag(x, y, s, ha='left'): txt(x, y, s, FS, ha=ha, color=OUT, italic=True)


def chip(x, y, w, h, fc, t, tc=INK, bold=True, size=FS):
    P.ax.add_patch(Rectangle((x, Y(y)), w, h, fc=fc, ec=LINE, lw=LW))
    P.ax.text(x + w / 2, Y(y) + h / 2, t, ha='center', va='center', fontsize=size, color=tc, fontweight='bold' if bold else 'normal')


def yn(x, y, t, ha='left'): P.ax.text(x, Y(y), t, fontsize=FY, ha=ha, va='center', color=OUT)


def plabel(x, y, l, title=None):
    txt(x, y, l, FL, True)
    if title: txt(x + 4.2, y, title, FT, True)


def chevron(x, y, w, h, fc, first=False, tip=3.0):
    pts = [(x, y), (x + w - tip, y), (x + w, y + h / 2), (x + w - tip, y + h), (x, y + h)]
    if not first: pts.append((x + tip, y + h / 2))
    P.ax.add_patch(Polygon([(a, Y(b)) for a, b in pts], closed=True, fc=fc, ec='none'))


# ---------------------------------------------------------------- data
EVENTS = common.revised('04_protection_chain_matrix_v1.1.0.csv')
N_EVENTS = len(EVENTS)
YEARS = sorted(int(r['year'][:4]) for r in EVENTS)
assert [r['event_id'] for r in EVENTS] == common.EVENT_ORDER, 'event list differs from the 11 events of the study'
AHR = common.revised('03_ahr_evidence_matrix_v1.1.0.csv')
FIELDS = list(AHR[0].keys())
assert len(FIELDS) == 14, FIELDS
REC = []
for var in ('protective_action_street_planned', 'protective_action_street_executed'):
    hit = [r for r in AHR if r['sub_unit'] == 'LEBENSHILFE' and r['variable'] == var]
    assert len(hit) == 1, var
    REC.append(hit[0])


# Panels b and c share one bottom line: the height that panel c needs beyond panel b is given to the vertical spaces of
# panel b in these fixed shares (tier boxes, gaps between tiers, news box, gap before the stopping rule, gap above the route
# circles, connector to the recorded-value bar, gap before the closing note).
SHARE = dict(tier=0.40, tier_gap=0.09, news=0.10, before_rule=0.17, above_routes=0.08, connector=0.08, before_note=0.08)
assert abs(sum(SHARE.values()) - 1) < 1e-9


def fig2(extra=0.0):
    X = {k: v * extra for k, v in SHARE.items()}
    # ---- a: event selection
    plabel(1, 0, 'a', 'Event selection')
    y = 6.0; h = 19.6; tip = 3.6; ws = [50, 61, 40]; xs = [2]
    for w in ws[:-1]: xs.append(xs[-1] + w + 0.8)
    fills = ['#DCE6EF', '#C3D3E2', '#A9C0D5']
    T = [('1\u00a0 Set the period', 'Major disasters after 2015, the period set by the adoption of the Sendai Framework (Target G)'),
         ('2\u00a0 Require official records', 'Major disasters of different hazard types, purposively selected in jurisdictions with operating early-warning arrangements and official event-time records'),
         ('3\u00a0 Analyse each event', 'Each event analysed individually under the frozen evidence rules')]
    for i, (t, b) in enumerate(T):
        chevron(xs[i], y, ws[i], h, fills[i], first=(i == 0), tip=tip)
        x0 = xs[i] + (1.8 if i == 0 else tip + 1.4); wt = ws[i] - tip - (1.8 if i == 0 else tip + 1.4) - 1.0
        if wmm(t, FB, FPB) > wt: WARN.append(('step title wider than the step', t))
        txt(x0, y + 1.4, t, FB, True); txt(x0, y + 5.4, b, FS, width=wt, maxy=y + h - 0.6)
        note('a', t + ': ' + b)
    xr = xs[-1] + ws[-1] + 3.0; arrow(xr - 2.6, y + h / 2, xr, y + h / 2)
    rbox(xr, y + h / 2 - 4.6, W - 2 - xr, 9.2, fc=STEP, ec='none', r=0.8)
    t1 = f'{N_EVENTS} events'; t2 = f'{YEARS[0]}–{YEARS[-1]}'
    txt(xr + (W - 2 - xr) / 2, y + h / 2 - 3.6, t1, 8.4, True, ha='center', color='white')
    txt(xr + (W - 2 - xr) / 2, y + h / 2 + 0.2, t2, FS, ha='center', color='white')
    note('a', t1 + ' ' + t2)
    yn2 = y + h + 1.4
    tn = ('Not selection criteria: Early Warnings for All (used to position the findings) and national income. '
          'Requiring official records biases the set towards jurisdictions that publish detailed investigations.')
    txt(2, yn2, tn, FS, italic=True, color=OUT, width=W - 60); note('a', tn)
    outtag(W - 2, yn2, 'Supplementary Table 5', ha='right'); note('a', 'Supplementary Table 5')
    # ---- b: evidence collection (left)
    yb = yn2 + 9.0; xb = 2; wb = 89.5
    plabel(1, yb, 'b', 'Evidence collection')
    y = yb + 6.4
    txt(xb, y, 'Source hierarchy', FB, True)
    tiers = [('1', 'Official investigations; prosecutorial and parliamentary inquiries', '#2F4F6F', 'white'),
             ('2', 'Official disaster-management, local-government and scientific-agency chronologies', '#4A6A88', 'white'),
             ('3', 'Peer-reviewed event reconstructions', '#B7C7D6', INK)]
    yt = y + 4.0; th = 7.4 + X['tier'] / 3; tg = 0.9 + X['tier_gap'] / 3; tw = wb
    for i, (n, t, fc, tc) in enumerate(tiers):
        yy = yt + i * (th + tg)
        P.ax.add_patch(Rectangle((xb, Y(yy)), tw, th, fc=fc, ec='none'))
        P.ax.text(xb + 2.8, Y(yy) + th / 2, n, fontsize=8.0, fontweight='bold', color=tc, va='center', ha='center')
        nl = len(wrapmm(t, tw - 8, FB)); txt(xb + 5.6, yy + (th - nl * FB * 1.18 * 25.4 / 72) / 2, t, FB, color=tc, width=tw - 8)
        note('b', f'Source hierarchy {n}: {t}')
    yN = yt + 3 * (th + tg)
    tN = 'News: only for missing timestamps or to find primary sources;\nnever alone'   # line break as in the earlier figure
    hN = len(wrapmm(tN, tw - 4, FS)) * FS * 1.18 * 25.4 / 72 + 2.4 + X['news']
    rbox(xb, yN, tw, hN, fc='white', ls=(0, (2, 1.4)), r=0.6)
    txt(xb + 2.0, yN + 1.2 + X['news'] / 2, tN, FS, width=tw - 4); note('b', tN)
    # stopping rule row
    ys = yN + hN + 4.0 + X['before_rule']
    tS = 'Stopping rule, as designed: at most three high-quality source routes per focal variable'
    ys2 = txt(xb, ys, tS, FB, True, width=wb); note('b', tS)
    r = 5.0; cyr = ys2 + r + 2.0 + X['above_routes']; sp = 16.5; cx0 = xb + r + 0.4
    for k in range(3):
        cx = cx0 + k * sp
        P.ax.add_patch(Circle((cx, Y(cyr)), r, fc='white', ec=STEP, lw=LW))
        P.ax.text(cx, Y(cyr) - 1.1, 'Route', fontsize=FY, ha='center', va='center', color=INK)
        P.ax.text(cx, Y(cyr) + 1.7, str(k + 1), fontsize=8.0, fontweight='bold', ha='center', va='center', color=INK)
        if k < 2: arrow(cx + r, cyr, cx + sp - r, cyr)
        line([cx, cx], [cyr + r, cyr + r + 3.0])
    note('b', 'Route 1 -> Route 2 -> Route 3')
    yv = cyr + r + 3.0; GV = 4.4 + X['connector']
    line([cx0, cx0 + 2 * sp], [yv, yv]); arrow(cx0 + sp, yv, cx0 + sp, yv + GV)
    yn(cx0 + sp + 1.0, yv + GV / 2, 'resolved at any route'); note('b', 'resolved at any route')
    chip(xb, yv + GV, 2 * sp + 2 * r + 12, 5.2, OBS, 'Value recorded with source and basis', tc='white')
    note('b', 'Value recorded with source and basis [observed colour]')
    xu = cx0 + 2 * sp + r; xc2 = xb + wb - 26.0; arrow(xu, cyr, xc2, cyr); yn(xu + (xc2 - xu) / 2, cyr - 1.7, 'not resolved', ha='center')
    note('b', 'not resolved')
    P.ax.add_patch(Rectangle((xc2, Y(cyr - 4.0)), xb + wb - xc2, 8.0, fc=UNR, ec=LINE, lw=LW))
    P.ax.text(xc2 + (xb + wb - xc2) / 2, Y(cyr), 'Recorded as\nUnresolved', ha='center', va='center', fontsize=FS, fontweight='bold', color=INK, linespacing=1.1)
    note('b', 'Recorded as Unresolved [unresolved colour]')
    tU = 'Not filled from casualties, interpolation or weaker sources.'
    yU2 = txt(xc2, cyr + 5.0, tU, FS, width=xb + wb - xc2, italic=True); note('b', tU)
    tA = ('Application recorded for some variables only, so equal search effort across events cannot be shown; '
          'the search for unresolved stages was closed at the data lock (Methods).')
    yAp = txt(xb, max(yv + GV + 5.2 + 1.6 + X['before_note'], yU2 + 0.6), tA, FS, italic=True, color=OUT, width=wb); note('b', tA)
    yb_end = yAp + 1.0
    # ---- c: frozen 14-field schema with two records (right)
    xc = xb + wb + 5; wc = W - 2 - xc
    plabel(xc - 1, yb, 'c', 'Recording in the frozen 14-field schema')
    E = '(empty)'
    G = [('Unit', ['event_id', 'sub_unit', 'variable']), ('Value and time', ['value', 'time_start', 'time_end', 'time_precision']),
         ('Status', ['evidence_status', 'execution_state']), ('Action content', ['actionability_scope', 'directive_strength']),
         ('Provenance', ['source_id', 'source_section', 'exact_basis'])]
    assert sorted(f for _, fs in G for f in fs) == sorted(FIELDS)
    yc = yb + 6.4; lw_ = 25.5; vw = (wc - lw_ - 1.0) / 2; xl = xc; x1 = xl + lw_; x2 = x1 + vw + 1.0
    txt(x1 + 0.8, yc, 'Record 1', FS, True); txt(x2 + 0.8, yc, 'Record 2', FS, True)
    line([xl, xc + wc], [yc + 3.3, yc + 3.3], c=INK)
    yy = yc + 3.7; LH = FS * 1.12 * 25.4 / 72
    for g, fields in G:
        txt(xl + 0.4, yy + 0.35, g.upper(), FY, True, color=STEP); yy += 3.7
        for gi, lab in enumerate(fields):
            v1 = REC[0][lab] or E; v2 = REC[1][lab] or E
            note('c', f'{lab} | {v1} | {v2}')
            l1 = wrapmm(v1, vw - 1.6, FS); l2 = wrapmm(v2, vw - 1.6, FS)
            rh = max(len(l1), len(l2), 1) * LH + 1.0
            if gi % 2 == 0: P.ax.add_patch(Rectangle((xl, Y(yy)), wc, rh, fc='#F3F5F7', ec='none'))
            txt(xl + 0.6, yy + 0.5, lab, FS, ls=1.12)
            for xx, v in [(x1, v1), (x2, v2)]:
                fc = None; tc = OUT if v == E else INK
                if lab == 'evidence_status': fc = OBS if v == 'OBSERVED' else UNR; tc = 'white' if v == 'OBSERVED' else INK
                if fc: P.ax.add_patch(Rectangle((xx + 0.3, Y(yy) + 0.25), vw - 0.6, rh - 0.5, fc=fc, ec='none'))
                txt(xx + 0.8, yy + 0.5, v, FS, width=vw - 1.6, ls=1.12, color=tc, bold=lab in ('evidence_status', 'execution_state'), italic=(v == E))
            yy += rh
        yy += 0.6
    line([xl, xc + wc], [yy, yy], c=INK)
    tP = 'Plan observed, execution unresolved: two separate fields.'
    yy = txt(xl, yy + 1.0, tP, FS, italic=True, width=wc); note('c', tP)
    yc_end = txt(W - 2, yy + 0.6, 'Rows as deposited in Supplementary Data 3', FS, ha='right', color=OUT, italic=True)
    note('c', 'Rows as deposited in Supplementary Data 3')
    return yAp, yc_end            # bottom of the last text line of panel b and of panel c


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


if __name__ == '__main__':
    OUTD = common.FIGURES
    f = plt.figure(figsize=(W / 25.4, 1)); P.ax = f.add_axes([0, 0, 1, 1]); P.oy = 0
    b0, c0 = fig2(); EXTRA = c0 - b0; b1, c1 = fig2(EXTRA); plt.close(f); WARN.clear()
    assert EXTRA >= 0 and abs(b1 - c1) < 1e-6, (b0, c0, b1, c1)
    H = c1 + 1.7
    fig = plt.figure(figsize=(W / 25.4, H / 25.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis('off')
    P.ax = ax; P.oy = 0.4; P.record = True
    fig2(EXTRA)
    fig.savefig(os.path.join(OUTD, 'Fig2.pdf'), format='pdf', facecolor='white', metadata={'CreationDate': None, 'Creator': 'scripts/figures/fig2.py'})
    fig.savefig(os.path.join(OUTD, 'Fig2.svg'), format='svg', facecolor='white', metadata={'Date': None, 'Creator': 'scripts/figures/fig2.py'})
    buf = io.BytesIO(); fig.savefig(buf, format='png', dpi=600, facecolor='white'); buf.seek(0)
    im = Image.open(buf).convert('RGB')
    im.save(os.path.join(OUTD, 'Fig2_600dpi.png'), dpi=(600, 600))
    im.save(os.path.join(OUTD, 'Fig2_600dpi.tif'), dpi=(600, 600), compression='tiff_lzw')
    plt.close(fig)
    common.write_csv(os.path.join(common.RESULTS, 's10_fig2_drawn_content.csv'), ['panel', 'text_drawn'], DRAWN)
    print('mode all; canvas', W, 'x', round(H, 1), 'mm; events', N_EVENTS, YEARS[0], YEARS[-1], '; panel b bottom', round(b1, 2), 'panel c bottom', round(c1, 2), 'space added to panel b', round(EXTRA, 2), 'mm; overflow', WARN)
    for fn in ('Fig2.pdf', 'Fig2.svg', 'Fig2_600dpi.png', 'Fig2_600dpi.tif'): print(fn, sha(os.path.join(OUTD, fn)))
    print('s10_fig2_drawn_content.csv', sha(os.path.join(common.RESULTS, 's10_fig2_drawn_content.csv')))
