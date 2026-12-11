#!/usr/bin/env python3
"""Fig. 1 (183 x 150 mm), the figure file submitted with the revision. Panels a and b follow the production script of the submitted
figure (code/fig1_render_production_helvetica.py of version 1.0.0), now drawn from the corrected event matrix
data/revised_v1.1.0/04_protection_chain_matrix_v1.1.0.csv; panel c counts the primary discontinuities by transition, with the
connected chain and the events without an assignment shown separately; secondary discontinuities are not counted.
Typesetting of the revision (data, layout, colours and markers unchanged): Liberation Sans (Arial metrics) embedded in the PDF as
TrueType subsets and used for all four files; text 8 pt; thinnest lines 1 pt; the slash of the 'Partial' key drawn as in panel a;
'West Japan 2018' as in panel c; panel b header 'Connected' without a hyphen break; column headers of a and b on one baseline.
Paths are relative to the repository (scripts/common.py). No time stamps are written, so the outputs are byte-identical on re-run
with the same package versions and font.
Usage: python3 scripts/figures/fig1.py
Writes figures/Fig1.pdf, Fig1.svg, Fig1_600dpi.png, Fig1_600dpi.tif (RGB, 600 dpi, LZW) and results/s10_fig1_drawn_content.csv."""
import csv, sys, os, hashlib, matplotlib
from collections import Counter
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Ellipse
MODE = 'all'   # one run writes the PDF, SVG, PNG and TIFF with the same font, so that vector and raster files have identical text layout
# Start from matplotlib's own defaults (the matplotlibrc shipped with the package), so that settings of a particular
# installation or user configuration cannot change the output; then the settings of this figure. Glyphs are rasterised
# without hinting, as in the vector PDF.
plt.rcParams.update({k: v for k, v in matplotlib.rc_params_from_file(os.path.join(matplotlib.get_data_path(), 'matplotlibrc'),
                     use_default_template=True).items() if k != 'backend'})
plt.rcParams.update({'text.hinting': 'no_hinting', 'text.hinting_factor': 8, 'figure.dpi': 100})
plt.rcParams.update({'pdf.use14corefonts': False, 'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none', 'svg.hashsalt': 'fig1',
                     'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'Helvetica'], 'hatch.linewidth': 1.0})
# Liberation Sans: Arial-metric sans serif, embedded in the PDF as TrueType (Type 42) subsets; the SVG names Liberation Sans, Arial, Helvetica
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import repo_fonts; repo_fonts.use()   # Liberation Sans from the deposited font files (fonts/), not from the machine
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common
OUTD = common.FIGURES
DATA = os.path.join(common.REVISED, '04_protection_chain_matrix_v1.1.0.csv')
FROZ = os.path.join(common.FROZEN, '04_protection_chain_matrix.csv')
OBS = '#0072B2'; VER = '#E69F00'; UNR = '#ECEFF1'; BORD = '#3A3A3A'; INK = '#000000'; FS = 8.0; LW = 1.05
rows = list(csv.DictReader(open(DATA, encoding='utf-8-sig'))); D = {r['event_id']: r for r in rows}
froz = {r['event_id']: r for r in csv.DictReader(open(FROZ, encoding='utf-8-sig'))}
ORDER = ['WJAPAN2018', 'HAGIBIS2019', 'LEKIMA2019', 'BLACKSUMMER2019', 'ZHENGZHOU2021', 'AHR2021', 'BCHEAT2021', 'OSONG2023', 'MAUI2023', 'VALENCIA2024', 'BLATTEN2025']
LAB = {'WJAPAN2018': 'West Japan 2018', 'HAGIBIS2019': 'Hagibis 2019', 'LEKIMA2019': 'Lekima 2019', 'BLACKSUMMER2019': 'Black Summer 2019–20', 'ZHENGZHOU2021': 'Zhengzhou 2021',
       'AHR2021': 'Ahr 2021', 'BCHEAT2021': 'BC heat dome 2021', 'OSONG2023': 'Osong 2023', 'MAUI2023': 'Maui 2023', 'VALENCIA2024': 'Valencia 2024', 'BLATTEN2025': 'Blatten 2025'}
SHORT = {'WJAPAN2018': 'West Japan', 'HAGIBIS2019': 'Hagibis', 'LEKIMA2019': 'Lekima', 'BLACKSUMMER2019': 'Black Summer', 'ZHENGZHOU2021': 'Zhengzhou', 'AHR2021': 'Ahr',
         'BCHEAT2021': 'BC heat dome', 'OSONG2023': 'Osong', 'MAUI2023': 'Maui', 'VALENCIA2024': 'Valencia', 'BLATTEN2025': 'Blatten'}
BCOL = ['S2', 'S3', 'S4\nspec.', 'S4\nexec.', 'S4\nto S5', 'Connected']
# column of panel b for each primary and secondary discontinuity, read from break_stage of the corrected event matrix
COL = {t: i for i, t in enumerate(common.TRANSITIONS)}; COL['CONNECTED_CHAIN'] = 5
PRI = {e: COL[common.parse_break(D[e]['break_stage'])[0]] for e in ORDER if common.parse_break(D[e]['break_stage'])[0] != 'NO_ASSIGNMENT'}
SEC = {e: COL[common.parse_break(D[e]['break_stage'])[1]] for e in ORDER if common.parse_break(D[e]['break_stage'])[1]}
assert PRI == {'WJAPAN2018': 4, 'ZHENGZHOU2021': 1, 'AHR2021': 2, 'OSONG2023': 3, 'MAUI2023': 0, 'BLATTEN2025': 5} and SEC == {'ZHENGZHOU2021': 3, 'MAUI2023': 4}
# ---- re-count from the event matrix (break_stage), and check against the marker table used for panel b ----
def cat(s):
    s = s.strip()
    if s.startswith('none'): return 5
    if s == 'UNRESOLVED': return None
    p = s.split('|')[0].replace('primary=', '').strip()
    return {'S2/T_public_authoritative_warning_inadequacy': 0, 'S3_institutional_activation_delay': 1, 'S4_protective_action_specification_deficit (scope': 2,
            'S4_protective_action_execution': 3, 'S4_to_S5_incomplete_protection_conversion': 4}[p.split(' (')[0] + (' (scope' if '(scope' in p else '')]
def scat(s):
    if 'secondary=' not in s: return None
    q = s.split('secondary=')[1].strip()
    return {'S4_protective_action_execution': 3, 'S4_to_S5_evacuation_coordination_conversion': 4}[q]
for e in ORDER:
    assert D[e]['break_stage'] == froz[e]['break_stage'], e          # break assignments are unchanged from the frozen file
    assert cat(D[e]['break_stage']) == PRI.get(e), (e, cat(D[e]['break_stage']))
    assert scat(D[e]['break_stage']) == SEC.get(e), e
prim = Counter(v for e, v in PRI.items() if v < 5); assert sum(prim.values()) == 5 and all(prim[k] == 1 for k in range(5))
NONE = [e for e in ORDER if e not in PRI]; assert len(NONE) == 5
MM = 1 / 25.4; FW = 183; FH = 150
fig = plt.figure(figsize=(FW * MM, FH * MM))
def R(x, y, w, h): return [x, y, w, h]
# ---------------- panel a (drawing unchanged) ----------------
axa = fig.add_axes(R(0.215, 0.400, 0.285, 0.520)); axa.set_xlim(0, 5); axa.set_ylim(11, 0); axa.axis('off')
for j, s in enumerate(['S1', 'S2', 'S3', 'S4', 'S5']): axa.text(j + 0.5, -0.305, s, ha='center', va='baseline', fontsize=FS, color=INK)   # same baseline as panel b
for i, e in enumerate(ORDER):
    r = D[e]; axa.text(-0.16, i + 0.5, LAB[e], ha='right', va='center', fontsize=FS, color=INK)
    for j, s in enumerate(['S1', 'S2', 'S3', 'S4', 'S5']):
        st = r[s + '_status']; ex = r.get(s + '_execution_state', '')
        axa.add_patch(Rectangle((j + 0.09, i + 0.16), 0.82, 0.68, facecolor={'OBSERVED': OBS, 'VERIFIED_0': VER, 'UNRESOLVED': UNR}[st], edgecolor=BORD, lw=LW, zorder=2))
        cx, cy = j + 0.5, i + 0.5
        if ex == 'PARTIAL': axa.plot([cx - 0.19, cx + 0.19], [cy + 0.19, cy - 0.19], color='black', lw=1.1, solid_capstyle='round', zorder=3)
        elif ex == 'NOT_EXECUTED':
            dd = 0.16
            axa.plot([cx - dd, cx + dd], [cy - dd, cy + dd], color='black', lw=1.2, solid_capstyle='round', zorder=3)
            axa.plot([cx - dd, cx + dd], [cy + dd, cy - dd], color='black', lw=1.2, solid_capstyle='round', zorder=3)
# ---------------- panel b (drawing unchanged) ----------------
axb = fig.add_axes(R(0.560, 0.400, 0.425, 0.520)); axb.set_xlim(0, 6); axb.set_ylim(11, 0); axb.axis('off')
axb_rx = 0.155; axb_ry = axb_rx * (0.425 * FW) / (0.520 * FH) * (11.0 / 6.0)
def hm(ax, x, y, rx, ry):
    e_ = Ellipse((x, y), 2 * rx, 2 * ry, facecolor='white', edgecolor=INK, lw=1.1, zorder=4); ax.add_patch(e_)
    for k in (-0.62, 0.0, 0.62):
        ax.plot([x - rx * 0.80 + k * rx, x + rx * 0.80 + k * rx], [y + ry * 0.80, y - ry * 0.80], color=INK, lw=1.1, solid_capstyle='butt', zorder=5, clip_path=e_)
HB = -0.305; HL = 8 * 1.30 / 72 * 25.4 / (0.520 * FH / 11)   # header baseline (data units) and line step (8 pt x 1.30)
for j, h in enumerate(BCOL):   # each header line on a common baseline, so that 'spec.', 'exec.', 'to S5' and single-line labels align
    for k, ln in enumerate(reversed(h.split('\n'))): axb.text(j + 0.5, HB - k * HL, ln, ha='center', va='baseline', fontsize=FS, color=INK)
for i, e in enumerate(ORDER):
    axb.plot([0.10, 5.90], [i + 0.5, i + 0.5], color='#BFBFBF', lw=1.0, zorder=1)
    if e not in PRI: continue
    p = PRI[e]
    if e in SEC: axb.scatter([SEC[e] + 0.5], [i + 0.5], s=26, c=INK, edgecolors=INK, linewidths=LW, zorder=4)
    if e == 'AHR2021': hm(axb, p + 0.5, i + 0.5, axb_rx, axb_ry)
    elif e == 'BLATTEN2025': axb.scatter([p + 0.5], [i + 0.5], s=110, facecolors='white', edgecolors=INK, linewidths=1.4, zorder=4)
    else: axb.scatter([p + 0.5], [i + 0.5], s=110, c=INK, edgecolors=INK, linewidths=LW, zorder=4)
fig.text(0.020, 0.950, 'a', fontsize=8, fontweight='bold', color=INK)
fig.text(0.540, 0.950, 'b', fontsize=8, fontweight='bold', color=INK)
# ---------------- keys of a and b (bottom left, mm) ----------------
YB = 56.0                                    # height of the bottom band (mm); a and b start at 60 mm
axk = fig.add_axes([0, 0, 96 / FW, YB / FH]); axk.set_xlim(0, 96); axk.set_ylim(0, YB); axk.axis('off')
for k, ln in enumerate(['S1 hazard knowledge · S2 actionable risk information', 'S3 institutional activation · S4 protective action',
                        'S5 actual human protective action', 'S4 spec., specification · S4 exec., execution']):
    axk.text(4.0, 53.0 - 3.6 * k, ln, ha='left', va='center', fontsize=FS, color=INK)
def sw(x, y, fc, txt, slash=False, cross=False):
    axk.add_patch(Rectangle((x, y - 2.0), 6.4, 4.0, facecolor=fc, edgecolor=BORD, lw=1.0)); cx = x + 3.2
    if slash: axk.plot([cx - 1.5, cx + 1.5], [y - 1.4, y + 1.4], color='black', lw=1.1, solid_capstyle='round')   # same direction as panel a
    if cross:
        axk.plot([cx - 1.3, cx + 1.3], [y - 1.3, y + 1.3], color='black', lw=1.1, solid_capstyle='round')
        axk.plot([cx - 1.3, cx + 1.3], [y + 1.3, y - 1.3], color='black', lw=1.1, solid_capstyle='round')
    axk.text(x + 8.6, y, txt, ha='left', va='center', fontsize=FS, color=INK)
axk.text(4.0, 36.5, 'Evidence status', ha='left', va='center', fontsize=FS, color=INK, fontweight='bold')
sw(4.0, 31.0, OBS, 'Observed'); sw(4.0, 25.5, VER, 'Documented non-execution'); sw(4.0, 20.0, UNR, 'Unresolved')
axk.text(4.0, 13.5, 'Execution state', ha='left', va='center', fontsize=FS, color=INK, fontweight='bold')
sw(4.0, 8.0, OBS, 'Partial', slash=True); sw(4.0, 2.5, VER, 'Not executed', cross=True)
XB = 54.0
axk.text(XB, 36.5, 'Break assignment', ha='left', va='center', fontsize=FS, color=INK, fontweight='bold')
axk.scatter([XB + 2.4], [31.0], s=80, c=INK, edgecolors=INK, linewidths=LW); axk.text(XB + 6.4, 31.0, 'Primary', ha='left', va='center', fontsize=FS, color=INK)
axk.scatter([XB + 2.4], [25.5], s=20, c=INK, edgecolors=INK, linewidths=LW); axk.text(XB + 6.4, 25.5, 'Secondary', ha='left', va='center', fontsize=FS, color=INK)
hm(axk, XB + 2.4, 20.0, 1.9, 1.9); axk.text(XB + 6.4, 20.0, 'Secondhand extraction\nincluded', ha='left', va='center', fontsize=FS, color=INK, linespacing=1.15)
axk.scatter([XB + 2.4], [12.5], s=80, facecolors='white', edgecolors=INK, linewidths=1.3); axk.text(XB + 6.4, 12.5, 'Connected chain\n(no discontinuity)', ha='left', va='center', fontsize=FS, color=INK, linespacing=1.15)
# ---------------- panel c (bottom right, mm) ----------------
X_L = 99.0; axc = fig.add_axes([X_L / FW, 0, (FW - X_L) / FW, YB / FH]); axc.set_xlim(X_L, FW); axc.set_ylim(0, YB); axc.axis('off')
fig.text(0.540, (YB - 3.0) / FH, 'c', fontsize=8, fontweight='bold', color=INK, va='center')
X0 = 132.0; U = 6.0; BH = 3.0; XL = 104.0
CATS = ['S2 public delivery', 'S3 activation', 'S4 specification', 'S4 execution', 'S4 to S5 conversion']
inv = {v: e for e, v in PRI.items()}
axc.text(XL, YB - 3.0, 'Primary discontinuity (n = 5)', ha='left', va='center', fontsize=FS, color=INK)
ys = [YB - 8.5 - 4.3 * k for k in range(5)]
for k, y in enumerate(ys):
    e = inv[k]
    axc.text(XL, y, CATS[k], ha='left', va='center', fontsize=FS, color=INK)
    axc.add_patch(Rectangle((X0, y - BH / 2), U * prim[k], BH, facecolor='white' if e == 'AHR2021' else INK, edgecolor=INK, lw=1.0, hatch='/////' if e == 'AHR2021' else None))
    axc.text(X0 + U * prim[k] + 1.4, y, SHORT[e], ha='left', va='center', fontsize=FS, color=INK)
y2 = ys[-1] - 5.4
axc.text(XL, y2, 'Other events (n = 6)', ha='left', va='center', fontsize=FS, color=INK)
y3, y4 = y2 - 4.5, y2 - 9.0
axc.text(XL, y3, 'Connected chain', ha='left', va='center', fontsize=FS, color=INK)
axc.add_patch(Rectangle((X0, y3 - BH / 2), U * 1, BH, facecolor='white', edgecolor=INK, lw=1.0))
axc.text(X0 + U + 1.4, y3, 'Blatten', ha='left', va='center', fontsize=FS, color=INK)
axc.text(XL, y4, 'No assignment', ha='left', va='center', fontsize=FS, color=INK)
axc.add_patch(Rectangle((X0, y4 - BH / 2), U * len(NONE), BH, facecolor=UNR, edgecolor=BORD, lw=1.0))
ya = y4 - 4.2
axc.plot([X0, X0 + 5 * U], [ya, ya], color=INK, lw=1.0)
for t in range(6):
    axc.plot([X0 + t * U, X0 + t * U], [ya, ya - 0.9], color=INK, lw=1.0)
    axc.text(X0 + t * U, ya - 1.6, str(t), ha='center', va='top', fontsize=FS, color=INK)
axc.text(X0 + 2.5 * U, ya - 5.6, 'Events', ha='center', va='top', fontsize=FS, color=INK)
assert ya - 9.5 > 0, ya
os.makedirs(OUTD, exist_ok=True)
if True:
    fig.savefig(os.path.join(OUTD, 'Fig1.pdf'), format='pdf', pad_inches=0, facecolor='white', metadata={'CreationDate': None, 'Creator': 'scripts/figures/fig1.py'})
    fig.savefig(os.path.join(OUTD, 'Fig1.svg'), format='svg', pad_inches=0, facecolor='white', metadata={'Date': None})   # no time stamps: byte-identical on re-run
if True:
    from PIL import Image
    tmp = os.path.join(OUTD, '_tmp.png'); fig.savefig(tmp, dpi=600, pad_inches=0, facecolor='white')
    im = Image.open(tmp).convert('RGB'); os.remove(tmp)   # RGB without alpha (journal: RGB colour)
    im.save(os.path.join(OUTD, 'Fig1_600dpi.png'), dpi=(600, 600)); im.save(os.path.join(OUTD, 'Fig1_600dpi.tif'), dpi=(600, 600), compression='tiff_lzw')
# drawn cells (panel a) and markers (panels b, c) written out for the cell-level check
with open(os.path.join(common.RESULTS, 's10_fig1_drawn_content.csv'), 'w', newline='') as h:
    w = csv.writer(h, lineterminator='\n'); w.writerow(['event_id', 'label', 'stage', 'evidence_status', 'execution_state', 'mark'])
    for e in ORDER:
        for s_ in ['S1', 'S2', 'S3', 'S4', 'S5']:
            ex = D[e].get(s_ + '_execution_state', '')
            w.writerow([e, LAB[e], s_, D[e][s_ + '_status'], ex, {'PARTIAL': 'slash', 'NOT_EXECUTED': 'x'}.get(ex, '')])
        w.writerow([e, LAB[e], 'panel b primary', BCOL[PRI[e]].replace('\n', ' ') if e in PRI else 'none', BCOL[SEC[e]].replace('\n', ' ') if e in SEC else '', 'hatched' if e == 'AHR2021' else ('open' if e == 'BLATTEN2025' else ('filled' if e in PRI else ''))])
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
for f in sorted(os.listdir(OUTD)):
    if f.startswith('Fig1'): print(f, sha(os.path.join(OUTD, f)))
print('s10_fig1_drawn_content.csv', sha(os.path.join(common.RESULTS, 's10_fig1_drawn_content.csv')))
print('mode %s; canvas %d x %d mm; data %s %s; primary counts %s; none %s' % (MODE, FW, FH, os.path.relpath(DATA, common.ROOT), sha(DATA)[:16], dict(prim), NONE))
