"""Cell-by-cell cross-check of Tables 1 and 2: manuscript tables, repository reproductions (from Supplementary Data 4 and
the Table 2 attribution file), SI Supplementary Tables 8 and 9, and Supplementary Data 1 and 4.
Usage: python3 cross_check_tables.py <manuscript.docx> <SI.docx> <repository root> <output dir>"""
import sys, os, csv, re
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
MS, SI, REPO, OUT = sys.argv[1:5]
def clean(s): return s.replace('​', '').replace('\xa0', ' ').strip()
def rcsv(p): return list(csv.DictReader(open(p, encoding='utf-8-sig')))
md = Document(MS); mt = [[[clean(c.text) for c in r.cells] for r in t.rows] for t in md.tables]
sd = Document(SI); items = list(sd.element.body.iterchildren()); cap = None; st = {}
for e in items:
    if e.tag.endswith('}p'):
        t = Paragraph(e, sd).text.strip()
        if t.startswith('Supplementary Table'): cap = t.split(' - ')[0].split('\n')[0]
    elif e.tag.endswith('}tbl') and cap in ('Supplementary Table 8', 'Supplementary Table 9'):
        rows = [[clean(c.text) for c in r.cells] for r in Table(e, sd).rows]
        merged = [rows[0]]
        for r in rows[1:]:
            if r[0].endswith('(continued)'):
                assert r[0] == merged[-1][0] + ' (continued)', r[0]
                merged[-1] = [merged[-1][0]] + [a if not b else (a + ' ' + b if a else b) for a, b in zip(merged[-1][1:], r[1:])]
            else: merged.append(r)
        st[cap] = merged
res = []
def add(table, row, col, a_name, a, b_name, b):
    res.append([table, row, col, a_name, a, b_name, b, 'same' if a == b else 'DIFFERENT'])
# ---- Table 1
T1 = mt[0]; R1 = rcsv(os.path.join(REPO, 'tables', 'Table1_reproduced.csv')); S8 = st['Supplementary Table 8']
h = T1[0]; assert h == ['Event', 'Hazard', 'S1', 'S2', 'S3', 'S4', 'S5', 'Break or connected status'], h
h8 = S8[0]
for i in range(1, 12):
    for j, col in enumerate(h):
        add('Table 1', i, col, 'manuscript', T1[i][j], 'reproduced from SD4', R1[i - 1][col])
        add('Table 1', i, col, 'manuscript', T1[i][j], 'SI ST8', S8[i][h8.index(col)])
# SD4 status codes behind the stage cells
SD4 = rcsv(os.path.join(REPO, 'data', 'revised_v1.1.0', '04_protection_chain_matrix_v1.1.0.csv'))
code = {'OBSERVED': 'Observed', 'UNRESOLVED': 'Unresolved', 'VERIFIED_0': 'Documented non-execution'}
for i, r in enumerate(SD4, 1):
    for s in ('S1', 'S2', 'S3', 'S4', 'S5'):
        v = code[r[s + '_status']] + (' (partial)' if r[s + '_status'] == 'OBSERVED' and r.get(s + '_execution_state', '') == 'PARTIAL' else '')
        add('Table 1', i, s, 'manuscript', T1[i][h.index(s)], 'SD4 status/execution state', v)
# ---- Table 2
T2 = mt[1]; R2 = rcsv(os.path.join(REPO, 'tables', 'Table2_reproduced.csv')); S9 = st['Supplementary Table 9']
h2 = T2[0]; h9 = S9[0]
assert h2 == ['Event and locality', 'Authority', 'Request', 'Dispatch', 'Arrival', 'Deployment', 'Field action', 'Relation to local impact'], h2
assert len(T2) == 16 and len(S9) == 16, (len(T2), len(S9))
for i in range(1, 16):
    for j, col in enumerate(h2):
        add('Table 2', i, col, 'manuscript', T2[i][j], 'reproduced (attribution file)', R2[i - 1][col])
    for col in ('Event and locality', 'Relation to local impact'):
        add('Table 2', i, col, 'manuscript', T2[i][h2.index(col)], 'SI ST9', S9[i][h9.index(col)])
    # symbol versus ST9 entry: unresolved (open circle) where the ST9 entry for the state, after an institution prefix, starts with "Unresolved"
    for col in h2[1:7]:
        e = S9[i][h9.index(col)]
        body = e.split(': ', 1)[1] if (': ' in e and col == 'Authority') else e
        st9 = 'unresolved' if body.startswith('Unresolved') else 'entry'
        sym = T2[i][h2.index(col)]
        tab = 'unresolved' if sym == '○' else 'entry'
        res.append(['Table 2', i, col, 'manuscript symbol', sym, 'SI ST9 entry (first 70 characters)', e[:70],
                    'same' if st9 == tab else 'CHECK'])
SD1 = rcsv(os.path.join(REPO, 'data', 'revised_v1.1.0', '01_mobilisation_matrix_v1.1.0.csv'))
assert len(SD1) == 15
# SD1 rows are matched to Table 2 rows by event and locality; relation codes are written out as in the table
LOC = {('WJAPAN2018', 'Mabi (Kurashiki)'): 'West Japan 2018 — Mabi, Kurashiki', ('HAGIBIS2019', 'National'): 'Hagibis 2019 — Nationwide',
       ('LEKIMA2019', 'Zhejiang Province'): 'Lekima 2019 — Zhejiang province',
       ('BLACKSUMMER2019', 'Whole season (no single event-wide T0)'): 'Black Summer 2019–20 — Whole season (no single event-wide reference)',
       ('ZHENGZHOU2021', 'Mountainous districts'): 'Zhengzhou 2021 — Mountainous districts', ('ZHENGZHOU2021', 'Urban core'): 'Zhengzhou 2021 — Urban core',
       ('AHR2021', 'Altenahr'): 'Ahr valley 2021 — Altenahr', ('AHR2021', 'Bad Neuenahr-Ahrweiler'): 'Ahr valley 2021 — Bad Neuenahr-Ahrweiler',
       ('AHR2021', 'Sinzig'): 'Ahr valley 2021 — Sinzig', ('BCHEAT2021', 'British Columbia province-wide'): 'BC heat dome 2021 — British Columbia',
       ('OSONG2023', 'Gungpyeong 2 Underpass'): 'Osong 2023 — Gungpyeong 2 underpass', ('MAUI2023', 'Lahaina'): 'Maui 2023 — Lahaina',
       ('VALENCIA2024', 'Utiel-Requena'): 'Valencia 2024 — Utiel-Requena', ('VALENCIA2024', "Poyo / L'Horta Sud"): "Valencia 2024 — Poyo / L'Horta Sud",
       ('BLATTEN2025', 'Blatten'): 'Blatten 2025 — Blatten'}
CODE = {'POST': 'Post-impact', 'IMPACT_OVERLAP': 'Impact-overlapping', 'UNRESOLVED': 'Unresolved'}
rowof = {T2[i][0]: i for i in range(1, 16)}
assert sorted(LOC.values()) == sorted(rowof), 'locality labels'
for r in SD1:
    lab = LOC[(r['event_id'], r['locality'])]; i = rowof[lab]; v = r['P2_temporal_relation']; t = T2[i][7]
    w = CODE.get(v, v)
    if w == t: res.append(['Table 2', i, 'Relation to local impact', 'manuscript', t, 'SD1 P2_temporal_relation', v, 'same'])
    elif v.startswith('PRE relative to landfall') and (t == 'Pre-impact' + v[3:] or t == 'Before landfall' + v[len('PRE relative to landfall'):]):
        res.append(['Table 2', i, 'Relation to local impact', 'manuscript', t, 'SD1 P2_temporal_relation', v, 'same (code PRE written out)'])
    else: res.append(['Table 2', i, 'Relation to local impact', 'manuscript', t, 'SD1 P2_temporal_relation', v, 'DIFFERENT'])
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'tables_cross_check.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['table', 'row', 'column', 'source_a', 'value_a', 'source_b', 'value_b', 'result']); w.writerows(res)
from collections import Counter
c = Counter((r[0], r[5], r[7]) for r in res)
for k in sorted(c): print(k, c[k])
for r in res:
    if r[7] != 'same': print(r)
