#!/usr/bin/env python3
"""Fig. 4 (183 mm wide), the figure file submitted with the revision: independent re-coding added in revision.
a, procedure; b, raw agreement and Cohen's kappa of each pair of codings in the first returns, with Fleiss' kappa of the three
codings; c, cause and decision for each unit on which a coder differed from the classification as submitted.
All numbers are read from the results written by scripts/s07_agreement.py (results/s07_cohen_kappa.csv,
s07_fleiss_kappa.csv and s07_examination_by_cause.csv), which Supplementary Tables 3 and 4 report.
Wording, colours and panel structure are those of the earlier Fig. 4 script (scripts/figures/figs_2_3_4.py, now removed). Typesetting of
the revision, as for Figs 1 and 2 (scripts/figures/figkit.py): width 183 mm; Liberation Sans embedded; text and panel labels
8 pt; thinnest lines 1 pt, hatching included; each text line on its own baseline; the 0%, 50% and 100% labels of the bar
scale set 1.3 mm lower, clear of the Fleiss' kappa line above them; panels b and c end on one bottom line (the
space that the longer panel needs is distributed over the vertical spaces of the shorter one).
Usage: python3 scripts/figures/fig4.py
Writes figures/Fig4.pdf, Fig4.svg, Fig4_600dpi.png, Fig4_600dpi.tif and results/s10_fig4_drawn_content.csv."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figkit import *

EXR = common.read_csv(os.path.join(common.RESULTS, 's07_examination_by_cause.csv'))
NU = sum(int(r['units']) for r in EXR)
NCOR = sum(int(r['units']) for r in EXR if r['decision'] == 'corrected')
CK = {(r['variable'], r['coding_1'], r['coding_2']): r for r in common.read_csv(os.path.join(common.RESULTS, 's07_cohen_kappa.csv'))}
FK = {(r['variable'], r['codings']): r for r in common.read_csv(os.path.join(common.RESULTS, 's07_fleiss_kappa.csv'))}
EX = {(r['cause'], r['decision']): int(r['units']) for r in EXR}
CA = ['Difference of interpretation', 'Omission in the evidence dossier', 'Not established', 'Error in the submitted value',
      'Deficiency of the coding instructions']
ROWS = [(c, EX.get((c, 'corrected'), 0), EX.get((c, 'retained'), 0), EX.get((c, 'retained, final return of Coder B only'), 0)) for c in CA]
assert sum(EX.values()) == sum(a + b + c for _, a, b, c in ROWS) == NU
NC, NR, NF = (sum(r[i] for r in ROWS) for i in (1, 2, 3))
HATCH = '//////'


def fig4(Eb=0.0, Ec=0.0):
    plabel(1, 0, 'a', 'Independent re-coding, added in revision', panel='a')
    y = 6.6; g = 4.0; n = 5; w = (W - 4 - (n - 1) * g) / n; xs = [2 + i * (w + g) for i in range(n)]
    B = [(f'1{NBSP} Material', 'Definitions, operational manual and evidence dossiers with source passages. Withheld: original '
          'classifications, manuscript, dataset, agreement.'),
         (f'2{NBSP} Two coders', 'Coders B and C, with no part in the original coding, re-code all 11 events: 55 stage cells and all '
          'discontinuity judgements, including the six submitted assignments.'),
         (f'3{NBSP} Agreement', 'Mapping rule fixed on 4 Dec 2026, before any comparison, and applied to both coders; unmapped entries '
          'excluded, not converted.'),
         (f'4{NBSP} Examination', f'{NU} differing units checked by the author against the official record (not a consensus between '
          f'coders): {NCOR} corrected, {NU - NCOR} retained.'),
         (f'5{NBSP} Descriptive checks', 'Leave-one-event-out; submitted versus corrected classification. Agreement not recalculated; '
          'no significance tests.')]
    h = max(len(wrapmm(b, w - 4)) for _, b in B) * mm(FS) * 1.18 + 7.4
    for i, (t, b) in enumerate(B):
        rbox(xs[i], y, w, h, fc=REV, ec=LINE, r=0.8)
        txt(xs[i] + 2, y + 1.4, t, FS, True, panel='a'); txt(xs[i] + 2, y + 5.6, b, FS, width=w - 4, maxy=y + h - 0.6, panel='a')
        if i < n - 1: arrow(xs[i] + w, y + h / 2, xs[i + 1], y + h / 2)
    ye = txt(2, y + h + 1.4, 'First returns are the primary analysis. The later returns of Coder B (eight in all, after contact with the '
             'author) are a sensitivity analysis only; the one supplement of Coder C changed no classification.', FS, italic=True,
             color=OUT, width=W - 4, panel='a')
    ye = outtag(W - 2, ye + 0.4, 'Methods; Supplementary Tables 3, 4, 6 and 7', panel='a')
    # ---- b: agreement (raw agreement bars, kappa as text)
    yb = ye + 5.0; wb = 98
    plabel(1, yb, 'b', 'Agreement with the classification as submitted, first returns', panel='b')

    def bl(var):
        lab = {('A', 'B_first'): 'Submitted vs Coder B', ('A', 'C'): 'Submitted vs Coder C', ('B_first', 'C'): 'Coder B vs Coder C'}
        return [(lab[k], int(CK[(var,) + k]['agreements']), int(CK[(var,) + k]['n_compared']), CK[(var,) + k]['kappa_2dp']) for k in lab]
    VS, VB = 'stage evidence status (55 cells)', 'primary discontinuity (11 events)'
    fs, fb = FK[(VS, 'A, B_first, C (primary)')], FK[(VB, 'A, B_first, C (primary)')]
    blocks = [('Stage evidence status (S1-S5): moderate agreement', bl(VS), "Fleiss' kappa, three codings: " + fs['kappa_2dp']),
              ('Location of the primary discontinuity: low agreement', bl(VB),
               "Fleiss' kappa, three codings: " + fb['kappa_2dp'] + ' (n = ' + fb['n_units_compared'] + ')')]
    xl0 = 2; lab_w = 30; x0 = xl0 + lab_w; bw = wb - lab_w - 30; yy = yb + 6.8 + 0.15 * Eb
    for bi, (title, rows, fl) in enumerate(blocks):
        txt(xl0, yy, title, FS, True, panel='b'); yy += 3.8 + 0.1 * Eb / 2
        for lab, a, nn, k in rows:
            txt(xl0, yy, lab, FS, panel='b')
            P.ax.add_patch(Rectangle((x0, Y(yy) + 0.2), bw, 2.6, fc='#EEF1F4', ec='none'))
            P.ax.add_patch(Rectangle((x0, Y(yy) + 0.2), bw * a / nn, 2.6, fc=STEP, ec='none'))
            txt(x0 + bw + 1.4, yy, f'{a}/{nn} ({100 * a / nn:.0f}%), kappa {k}', FS, panel='b')
            yy += 3.7 + 0.35 * Eb / 6
        txt(x0, yy + 0.1, fl, FS, italic=True, color=OUT, panel='b'); yy += 5.4 + (0.3 * Eb if bi == 0 else 0)
    for p in (0, 50, 100):
        ctext(x0 + bw * p / 100, yy + 0.9, f'{p}%', FS, color=OUT, panel='b')
    yB = txt(x0, yy + 3.2 + 0.1 * Eb, 'Bars: raw agreement', FS, color=OUT, panel='b')
    # ---- c: examination of the differing units
    xc = 2 + wb + 8; wc = W - 2 - xc
    plabel(xc - 1, yb, 'c', f'Examination of the {NU} differing units', panel='c')
    lab_w = 40; x0 = xc + lab_w; unit = (wc - lab_w - 8) / 8.0; yy = yb + 7.0
    for lab, cor, ret, fo in ROWS:
        txt(xc, yy, lab, FS, width=lab_w - 1, panel='c')
        x = x0
        for cnt, fc, hat in [(cor, OBS, None), (ret, RET, None), (fo, 'white', HATCH)]:
            if cnt:
                P.ax.add_patch(Rectangle((x, Y(yy) + 0.2), cnt * unit - 0.4, 2.8, fc=fc, ec=RET if hat else 'none', lw=LW, hatch=hat))
                x += cnt * unit
        txt(x + 1.0, yy, str(cor + ret + fo), FS, True, panel='c')
        note('c', f'{lab}: corrected {cor}, retained {ret}, retained (final return of Coder B only) {fo}')
        yy += max(5.6, LH(len(wrapmm(lab, lab_w - 1))) + 1.8) + Ec / len(ROWS)
    yk = yy + 1.8
    for k, (fc, hat, t) in enumerate([(OBS, None, f'Corrected ({NC})'), (RET, None, f'Retained ({NR})'),
                                      ('white', HATCH, f'Retained; final return of Coder B only ({NF})')]):
        xk = xc + (k % 2) * 30 if k < 2 else xc
        yk2 = yk + (0 if k < 2 else 4.0)
        P.ax.add_patch(Rectangle((xk, Y(yk2) + 0.4), 3.2, 2.4, fc=fc, ec=RET if hat else 'none', lw=LW, hatch=hat))
        txt(xk + 4.4, yk2, t, FS, panel='c')
    yy = txt(xc, yk + 8.6, 'All four corrections changed unresolved to observed. Agreement was not recalculated; the submitted '
             'classification is kept as dataset version 1.0.0.', FS, italic=True, width=wc, color=OUT, panel='c')
    yC = outtag(W - 2, yy + 0.6, 'Supplementary Table 4', panel='c')
    return max(yB, yC) + 3.0, yB, yC


if __name__ == '__main__':
    f = plt.figure(figsize=(W / 25.4, 1)); P.ax = f.add_axes([0, 0, 1, 1])
    _, yB, yC = fig4(); EB, EC = max(yC - yB, 0), max(yB - yC, 0)
    _, yB1, yC1 = fig4(EB, EC); plt.close(f); WARN.clear()
    assert abs(yB1 - yC1) < 1e-6, (yB, yC, yB1, yC1)
    print(f'panels b and c: space added to b {EB:.2f} mm, to c {EC:.2f} mm; both end at {yB1:.2f} mm')
    render(4, lambda: fig4(EB, EC)[0])
