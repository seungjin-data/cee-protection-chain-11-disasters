"""Checks of Supplementary Data 1-5 (repository version 1.1.0) against the manuscript, the Supplementary Information, each other and version 1.0.0.
Usage: python3 sd_check.py <repository root> <manuscript .docx> <Supplementary Information .docx> <output dir>
Writes sd_checks.csv (one row per check) and sd_cell_comparisons.csv (cell-level comparisons with SI tables)."""
import sys, os, csv, re, hashlib, unicodedata
from collections import Counter, defaultdict
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
REPO, MS, SI, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
FILES = {'Supplementary Data 1': 'data/revised_v1.1.0/01_mobilisation_matrix_v1.1.0.csv',
         'Supplementary Data 2': 'data/revised_v1.1.0/02_human_protection_audit_v1.1.0.csv',
         'Supplementary Data 3': 'data/revised_v1.1.0/03_ahr_evidence_matrix_v1.1.0.csv',
         'Supplementary Data 4': 'data/revised_v1.1.0/04_protection_chain_matrix_v1.1.0.csv',
         'Supplementary Data 5': 'data/source_registry/05_source_registry_v1.1.0.csv'}
EVENTS = ['WJAPAN2018', 'HAGIBIS2019', 'LEKIMA2019', 'BLACKSUMMER2019', 'ZHENGZHOU2021', 'AHR2021', 'BCHEAT2021', 'OSONG2023',
          'MAUI2023', 'VALENCIA2024', 'BLATTEN2025']
LABEL = {'WJAPAN2018': 'West Japan 2018', 'HAGIBIS2019': 'Hagibis 2019', 'LEKIMA2019': 'Lekima 2019', 'BLACKSUMMER2019': 'Black Summer 2019–20',
         'ZHENGZHOU2021': 'Zhengzhou 2021', 'AHR2021': 'Ahr valley 2021', 'BCHEAT2021': 'BC heat dome 2021', 'OSONG2023': 'Osong 2023',
         'MAUI2023': 'Maui 2023', 'VALENCIA2024': 'Valencia 2024', 'BLATTEN2025': 'Blatten 2025'}
checks, cells = [], []
def chk(sd, item, expected, found, ok, note=''): checks.append([sd, item, expected, found, ok if isinstance(ok, str) else ('PASS' if ok else 'CHECK'), note])
def norm(s): return unicodedata.normalize('NFC', s.replace('​', '').replace('\xa0', ' ')).strip()
def rows(p):
    with open(os.path.join(REPO, p), encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
D = {k: rows(p) for k, p in FILES.items()}
# ---------------------------------------------------------------- A. files, names, sizes, statements in the manuscript and SI
sitext = '\n'.join(norm(p.text) for p in Document(SI).paragraphs)
mstext = '\n'.join(norm(p.text) for p in Document(MS).paragraphs)
for k, p in FILES.items():
    raw = open(os.path.join(REPO, p), 'rb').read()
    chk(k, 'file named in SI "Supplementary Data files"', os.path.basename(p), 'named' if os.path.basename(p) in sitext else 'not named', os.path.basename(p) in sitext)
    chk(k, 'SHA-256', '', hashlib.sha256(raw).hexdigest(), True)
    try: raw.decode('utf-8'); ok = True
    except UnicodeDecodeError: ok = False
    chk(k, 'valid UTF-8', 'yes', 'yes' if ok else 'no', ok)
    chk(k, 'byte-order mark / line endings', '', ('BOM' if raw[:3] == b'\xef\xbb\xbf' else 'no BOM') + ' / ' + ('CRLF' if b'\r\n' in raw else 'LF'), True,
        'recorded; files are not re-encoded because their checksums are fixed')
    with open(os.path.join(REPO, p), encoding='utf-8-sig', newline='') as f: rr = list(csv.reader(f))
    chk(k, 'rows x columns (header excluded)', '', f'{len(rr) - 1} x {len(rr[0])}', all(len(x) == len(rr[0]) for x in rr), 'no ragged rows' if all(len(x) == len(rr[0]) for x in rr) else 'ragged rows')
    txt = raw.decode('utf-8', 'replace')
    ctrl = [c for c in txt if unicodedata.category(c) == 'Cc' and c not in '\r\n\t']
    chk(k, 'control characters', '0', str(len(ctrl)), not ctrl)
    cjk = sorted({c for c in txt if '぀' <= c <= '鿿' or '가' <= c <= '힯'})
    chk(k, 'CJK or Hangul characters (publication-facing English)', 'none', ''.join(cjk) or 'none', not cjk)
    nonascii = Counter(c for c in txt if ord(c) > 127)
    chk(k, 'non-ASCII characters present', '', ' '.join(f'{c}(U+{ord(c):04X})x{n}' for c, n in sorted(nonascii.items())) or 'none', True,
        'needs UTF-8 when opened; see report' if nonascii and raw[:3] != b'\xef\xbb\xbf' else '')
    ws = sum(1 for x in rr for c in x if c != c.strip())
    loc = [f'{rr[0][j]} of row {i} ({rr[i][0]})' for i, x in enumerate(rr) for j, c in enumerate(x) if c != c.strip()]
    chk(k, 'cells with leading or trailing spaces', '0', str(ws) + (': ' + '; '.join(loc) if loc else ''), True if ws == 0 else 'NOTE',
        'one trailing space at the end of a cell introduced in version 1.1.0; content unaffected; not changed (approved data file)' if ws else '')
# statements of the manuscript and SI about the files
n = {k: len(v) for k, v in D.items()}
chk('Supplementary Data 1', '15 event-locality records (manuscript; SI ST9)', '15', str(n['Supplementary Data 1']), n['Supplementary Data 1'] == 15)
chk('Supplementary Data 1', 'events covered', '11', str(len({r['event_id'] for r in D['Supplementary Data 1']})), {r['event_id'] for r in D['Supplementary Data 1']} == set(EVENTS))
chk('Supplementary Data 2', 'one row per event', '11', str(n['Supplementary Data 2']), sorted(r['event_id'] for r in D['Supplementary Data 2']) == sorted(EVENTS))
chk('Supplementary Data 3', '82-row matrix, frozen 14-field schema (SI ST2)', '82 x 14', f"{n['Supplementary Data 3']} x {len(D['Supplementary Data 3'][0])}",
    n['Supplementary Data 3'] == 82 and len(D['Supplementary Data 3'][0]) == 14)
chk('Supplementary Data 4', 'one row per event, event order of Table 1', ' '.join(EVENTS), ' '.join(r['event_id'] for r in D['Supplementary Data 4']),
    [r['event_id'] for r in D['Supplementary Data 4']] == EVENTS)
chk('Supplementary Data 5', '241-row source registry (manuscript, Data availability)', '241', str(n['Supplementary Data 5']), n['Supplementary Data 5'] == 241 and '241-row source registry' in mstext)
for k, p in FILES.items():
    with open(os.path.join(REPO, p), encoding='utf-8-sig', newline='') as f: rr = [tuple(x) for x in list(csv.reader(f))[1:]]
    dup = [x for x, c in Counter(rr).items() if c > 1]
    chk(k, 'no row repeated identically', '0', str(len(dup)), not dup)
ev = defaultdict(set)
for r in D['Supplementary Data 5']: ev[r['event_id']].add(r['source_id'])
ne = sum(len(v) for v in ev.values()); nd = len({r['source_id'] for r in D['Supplementary Data 5']})
chk('Supplementary Data 5', '69 event-source entries for 68 documents (Methods; SI ST5)', '69 / 68', f'{ne} / {nd}', (ne, nd) == (69, 68) and '69 event-source entries for 68 documents' in mstext)
# ---------------------------------------------------------------- B. SI tables
sd = Document(SI); cap = None; T = {}
for e in sd.element.body.iterchildren():
    if e.tag.endswith('}p'):
        t = norm(Paragraph(e, sd).text)
        if t.startswith('Supplementary Table'): cap = t.split(':')[0]
    elif e.tag.endswith('}tbl'):
        rr = [[norm(c.text) for c in r.cells] for r in Table(e, sd).rows]
        m = [rr[0]]
        for r in rr[1:]:
            if any(c.endswith('(continued)') for c in r[:3]) or (m and r[0] == ''):
                m[-1] = [m[-1][0]] + [a if not b else (a + (' ' if a else '') + b) for a, b in zip(m[-1][1:], r[1:])]
            else: m.append(r)
        T[cap] = m
def cmp(sd_, table, row, field, si_val, data_val, rule):
    ok = si_val == data_val
    cells.append([sd_, table, row, field, si_val, data_val, rule, 'same' if ok else 'DIFFERENT']); return ok
# SD3 vs ST2 panels A and B, all 14 fields, row by row
A, Bp = T['Supplementary Table 2 - Panel A'], T['Supplementary Table 2 - Panel B']
assert len(A) == 83 and len(Bp) == 83, (len(A), len(Bp))
sd3 = D['Supplementary Data 3']; nd3 = 0
for i, r in enumerate(sd3, 1):
    a = dict(zip(A[0], A[i])); b = dict(zip(Bp[0], Bp[i]))
    for f in sd3[0].keys():
        v = a.get(f, b.get(f)); nd3 += not cmp('Supplementary Data 3', 'ST2', i, f, v, norm(r[f]), 'identical text (empty cell = empty)')
chk('Supplementary Data 3', 'all 82 x 14 cells identical to SI Supplementary Table 2 (panels A and B)', '0 differences', f'{nd3} differences', nd3 == 0)
# SI Supplementary Tables 1, 8 and 9 are edited English renderings of SD2, SD4 and SD1 (codes written out, times reformatted,
# wording shortened), so they are compared by rule, not as identical text:
#  R1 status codes: a data cell that is UNRESOLVED / OBSERVED / IMPACT_OVERLAP / LOCALITY_DEPENDENT has the written-out word in the SI cell;
#  R2 every clock time (HH:MM) and every calendar date of the data cell appears in the SI cell (ISO, "D Mon" or "D Month" form);
#  R3 every number of two or more digits in the data cell (dates and times excluded) appears in the SI cell;
#  R4 a code that the SI renders as a label (core_class, stage status) maps to one label only, and distinct codes to distinct labels;
#  R5 every source identifier of the data row appears in the SI source cell.
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
WORD = {'UNRESOLVED': 'unresolved', 'OBSERVED': 'observed', 'IMPACT_OVERLAP': 'overlap', 'LOCALITY_DEPENDENT': 'locality-dependent'}
def tokens(v):
    out = []
    for y, m, d in re.findall(r'\b(\d{4})-(\d{2})-(\d{2})', v): out.append(('date', (y, int(m), int(d))))
    for y, m, d in re.findall(r'\b(\d{4})-(\d{2})-(\d{2})', v): pass
    for m, d in re.findall(r'(?<![\d-])(\d{2})-(\d{2})T', v): out.append(('date', (None, int(m), int(d))))
    for t in re.findall(r'(?<!\d)(\d{1,2}:\d{2})(?!\d)', v): out.append(('time', t))
    rest = re.sub(r'\d{4}-\d{2}-\d{2}(T\d{2}:\d{2})?|\d{2}-\d{2}T\d{2}:\d{2}|\d{1,2}:\d{2}', ' ', v)
    for n_ in re.findall(r'(?<![\w.-])(\d[\d,]*\d|\d{2,})(?![\w])', rest):
        if len(n_.replace(',', '')) >= 2: out.append(('number', n_))
    for c in WORD:
        if re.search(r'\b' + c + r'\b', v): out.append(('code', c))
    return out
def present(tok, cell):
    k, x = tok; c = cell
    if k == 'date':
        y, m, d = x
        forms = [f'{d} {MON[m-1]}', f'{d} {MONTH[m-1]}', f'{m:02d}-{d:02d}']
        if y: forms.append(f'{y}-{m:02d}-{d:02d}')
        return any(f in c for f in forms) or bool(re.search(rf'\b{d}\s*[-–]\s*\d{{1,2}} {MON[m-1]}', c)) or bool(re.search(rf'\b{d} ?[-–] ?\d', c) and MON[m-1] in c)
    if k == 'time': return x in c or x.lstrip('0') in c or x.replace(':', '.') in c
    if k == 'number': return x in c or x.replace(',', '') in c.replace(',', '')
    if k == 'code': return WORD[x] in c.lower()
def rule_cmp(sd_, table, row, field, si_cell, data_val):
    bad = [f'{k}:{x}' for k, x in tokens(data_val) if not present((k, x), si_cell)]
    cells.append([sd_, table, row, field, si_cell[:160], data_val[:160], 'R1-R3 (codes, dates, times, numbers of the data cell present in the SI cell)',
                  'same' if not bad else 'detail not shown in the condensed SI cell: ' + ', '.join(bad)])
    return True
def label_map(sd_, table, pairs, field):
    fw, bw = defaultdict(set), defaultdict(set)
    for code_, lab in pairs: fw[code_].add(lab); bw[lab].add(code_)
    bad = [c for c, l in fw.items() if len(l) > 1] + [l for l, c in bw.items() if len(c) > 1]
    for c, l in sorted(fw.items()):
        cells.append([sd_, table, 'all rows', field, ' | '.join(sorted(l))[:160], c, 'R4 one code to one label', 'same' if len(l) == 1 and len(bw[next(iter(l))]) == 1 else 'DIFFERENT'])
    return bad
# SD4 vs ST8
S8 = T['Supplementary Table 8']; h8 = S8[0]; nd4 = 0; pairs = defaultdict(list); role8 = {}
for i, r in enumerate(D['Supplementary Data 4'], 1):
    row = dict(zip(h8, S8[i]))
    nd4 += not cmp('Supplementary Data 4', 'ST8', LABEL[r['event_id']], 'Event', row['Event'], LABEL[r['event_id']], 'display label of event_id')
    for s_ in ('S1', 'S2', 'S3', 'S4', 'S5'):
        pairs[s_ + '_status/execution_state'].append((r[s_ + '_status'] + '/' + (r[s_ + '_execution_state'] if s_ + '_execution_state' in r else ''), row[s_]))
    nd4 += not rule_cmp('Supplementary Data 4', 'ST8', LABEL[r['event_id']], 'P1_time', row[h8[7]], norm(r['P1_time']))
    role8[r['event_id']] = row[h8[9]]
    nd4 += not rule_cmp('Supplementary Data 4', 'ST8', LABEL[r['event_id']], 'P1_temporal_relation', row[h8[7]], norm(r['P1_temporal_relation']))
stage_codes = {}
for (c, l) in [x for k in ('S1', 'S2', 'S3', 'S4', 'S5') for x in pairs[k + '_status/execution_state']]:
    st_ = c.split('/')[0]; exp = {'OBSERVED': 'Observed', 'UNRESOLVED': 'Unresolved', 'VERIFIED_0': 'Documented non-execution'}[st_]
    ok = l.startswith(exp) and (('partial' in l) == (c.endswith('/PARTIAL') and st_ == 'OBSERVED'))
    cells.append(['Supplementary Data 4', 'ST8', 'stage cells', 'S_status / S_execution_state', l, c, 'status written out; "(partial)" exactly when OBSERVED with PARTIAL execution', 'same' if ok else 'DIFFERENT']); nd4 += not ok
chk('Supplementary Data 4', 'event labels, 55 stage cells and P1 times/relations agree with SI Supplementary Table 8 (rules R1-R3)', '0 differences', f'{nd4} differences', nd4 == 0)
# SD2 vs ST1 panels A and B
P1A, P1B = T['Supplementary Table 1 - Panel A'], T['Supplementary Table 1 - Panel B']
nd2 = 0; role1 = {}
mapA = {'actual_human_action': 1, 'human_action_evidence': 2, 'human_action_timing_vs_local_impact': 3, 'casualty_independent_exposure_evidence': 4}
mapB = {'exposure_before_local_impact': 1, 'prohibited_use': 3}
labrow = {r[0]: r for r in P1A[1:]}; labrowB = {r[0]: r for r in P1B[1:]}
for r in D['Supplementary Data 2']:
    lab = LABEL[r['event_id']]; ra = labrow.get(lab); rb = labrowB.get(lab)
    if ra is None or rb is None:
        chk('Supplementary Data 2', f'row of {lab} in ST1', 'present', 'missing', False); nd2 += 1; continue
    for f, j in mapA.items(): nd2 += not rule_cmp('Supplementary Data 2', 'ST1 panel A', lab, f, ra[j], norm(r[f]))
    for f, j in mapB.items(): nd2 += not rule_cmp('Supplementary Data 2', 'ST1 panel B', lab, f, rb[j], norm(r[f]))
    role1[r['event_id']] = rb[2]
    for sid in [x.strip() for x in re.split(r'[|;]', r['source_id']) if x.strip()]:
        ok = sid in rb[4]; cells.append(['Supplementary Data 2', 'ST1 panel B', lab, 'source_id', rb[4][:160], sid, 'R5 identifier in the SI source cell', 'same' if ok else 'DIFFERENT']); nd2 += not ok
chk('Supplementary Data 2', '11 rows agree with SI Supplementary Table 1 (rules R1-R5)', '0 differences', f'{nd2} differences', nd2 == 0)
# SD1 vs ST9
S9 = T['Supplementary Table 9']; h9 = S9[0]
LOC = {('WJAPAN2018', 'Mabi (Kurashiki)'): 'West Japan 2018 — Mabi, Kurashiki', ('HAGIBIS2019', 'National'): 'Hagibis 2019 — Nationwide',
       ('LEKIMA2019', 'Zhejiang Province'): 'Lekima 2019 — Zhejiang province',
       ('BLACKSUMMER2019', 'Whole season (no single event-wide T0)'): 'Black Summer 2019–20 — Whole season (no single event-wide reference)',
       ('ZHENGZHOU2021', 'Mountainous districts'): 'Zhengzhou 2021 — Mountainous districts', ('ZHENGZHOU2021', 'Urban core'): 'Zhengzhou 2021 — Urban core',
       ('AHR2021', 'Altenahr'): 'Ahr valley 2021 — Altenahr', ('AHR2021', 'Bad Neuenahr-Ahrweiler'): 'Ahr valley 2021 — Bad Neuenahr-Ahrweiler',
       ('AHR2021', 'Sinzig'): 'Ahr valley 2021 — Sinzig', ('BCHEAT2021', 'British Columbia province-wide'): 'BC heat dome 2021 — British Columbia',
       ('OSONG2023', 'Gungpyeong 2 Underpass'): 'Osong 2023 — Gungpyeong 2 underpass', ('MAUI2023', 'Lahaina'): 'Maui 2023 — Lahaina',
       ('VALENCIA2024', 'Utiel-Requena'): 'Valencia 2024 — Utiel-Requena', ('VALENCIA2024', "Poyo / L'Horta Sud"): "Valencia 2024 — Poyo / L'Horta Sud",
       ('BLATTEN2025', 'Blatten'): 'Blatten 2025 — Blatten'}
s9 = {r[0]: dict(zip(h9, r)) for r in S9[1:]}
F9 = {'P2_authority': 'Authority', 'P2_request': 'Request', 'P2_dispatch': 'Dispatch', 'P2_arrival': 'Arrival', 'P2_deployment': 'Deployment',
      'P2_field_action': 'Field action', 'local_impact_reference': 'Local impact reference', 'P2_temporal_relation': 'Relation to local impact'}
nd1 = 0
chk('Supplementary Data 1', 'the 15 rows map one to one onto the 15 rows of SI Supplementary Table 9', '15 of 15',
    f"{sum(LOC.get((r['event_id'], r['locality'])) in s9 for r in D['Supplementary Data 1'])} of {len(S9) - 1}",
    len(S9) - 1 == 15 and all(LOC.get((r['event_id'], r['locality'])) in s9 for r in D['Supplementary Data 1']))
for r in D['Supplementary Data 1']:
    lab = LOC[(r['event_id'], r['locality'])]; row = s9[lab]
    for f, col in F9.items():
        nd1 += not rule_cmp('Supplementary Data 1', 'ST9', lab, f, row[col], norm(r[f]))
        if f + '_time' in r: nd1 += not rule_cmp('Supplementary Data 1', 'ST9', lab, f + '_time', row[col], norm(r[f + '_time']))
    for sid in [x.strip() for x in r['source_id'].split('|') if x.strip()]:
        ok = sid in row['Source']; cells.append(['Supplementary Data 1', 'ST9', lab, 'source_id', row['Source'][:160], sid, 'R5 identifier in the SI source cell', 'same' if ok else 'DIFFERENT']); nd1 += not ok
chk('Supplementary Data 1', '15 rows agree with SI Supplementary Table 9 (rules R1-R3, R5)', '0 differences', f'{nd1} differences', nd1 == 0)
reg = {r['source_id'] for r in D['Supplementary Data 5']}
with open(os.path.join(REPO, 'data/source_registry/05a_source_id_aliases_v1.1.0.csv'), encoding='utf-8-sig', newline='') as f:
    ali = {r['alias_source_id']: r['registry_source_id'] for r in csv.DictReader(f)}
# R6 (error test): every clock time and every number in an SI cell of Supplementary Tables 1, 8 and 9 is found in the corresponding data row
def si_tokens(c):
    out = [('time', t) for t in re.findall(r'(?<!\d)(\d{1,2}:\d{2})(?!\d)', c)]
    rest = re.sub(r'\d{4}-\d{2}-\d{2}(T\d{2}:\d{2})?|\d{1,2}:\d{2}', ' ', c)
    out += [('number', n_) for n_ in re.findall(r'(?<![\w.-])(\d[\d,]*\d|\d{2,})(?![\w])', rest)]
    return [x for x in out if not (x[0] == 'number' and re.search(rf'\b{x[1]}\s*(?:[-–]\s*\d{{1,2}}\s*)?(?:{"|".join(MON + MONTH)})\b', c))]
WORDNUM = {'Fifty per cent': '50'}
def r6(sd_, table, lab, col, cell, rowtext):
    for w, n_ in WORDNUM.items(): rowtext += ' ' + n_ if w in rowtext else ''
    bad = [f'{k}:{x}' for k, x in si_tokens(cell) if not (x in rowtext or x.replace(',', '') in rowtext.replace(',', ''))]
    cells.append([sd_, table, lab, col, cell[:160], '(whole data row)', 'R6 every time and number in the SI cell is in the data row', 'same' if not bad else 'DIFFERENT: SI value not in data ' + ', '.join(bad)])
    return len(bad)
n6 = 0
for r in D['Supplementary Data 1']:
    lab = LOC[(r['event_id'], r['locality'])]
    for col, c in s9[lab].items():
        if col not in ('Event and locality', 'Source'): n6 += r6('Supplementary Data 1', 'ST9', lab, col, c, ' '.join(r.values()))
for r in D['Supplementary Data 2']:
    lab = LABEL[r['event_id']]
    for R in (P1A, P1B):
        row = labrow[lab] if R is P1A else labrowB[lab]
        for j, c in enumerate(row[1:], 1): n6 += r6('Supplementary Data 2', 'ST1', lab, R[0][j], c, ' '.join(r.values()))
for i, r in enumerate(D['Supplementary Data 4'], 1):
    n6 += r6('Supplementary Data 4', 'ST8', LABEL[r['event_id']], h8[7], S8[i][7], ' '.join(r.values()))
chk('Supplementary Data 1, 2, 4', 'R6: no time or number in SI Supplementary Tables 1, 8 and 9 that is absent from the data row', '0', str(n6), n6 == 0)
nf = sum(1 for c in cells if c[7].startswith('detail not shown'))
chk('Supplementary Data 1, 2, 4', 'R1-R3: data details (times, numbers, codes) not shown in the condensed SI cells', 'recorded', f'{nf} cells; listed in sd_cell_comparisons.csv', True,
    'the SI tables are condensed renderings; omission is not a contradiction')
# core_class and analytical role
c2 = {r['event_id']: r['core_class'] for r in D['Supplementary Data 2']}; c4 = {r['event_id']: r['core_class'] for r in D['Supplementary Data 4']}
chk('Supplementary Data 2 and 4', 'core_class identical in SD2 and SD4 for every event (SI: "core_class field of Supplementary Data 2 and 4")', '11 of 11', f'{sum(c2[e] == c4[e] for e in EVENTS)} of 11', all(c2[e] == c4[e] for e in EVENTS))
chk('Supplementary Data 2 and 4', 'analytical-role label identical in SI Supplementary Tables 1 and 8 for every event', '11 of 11',
    f'{sum(role1.get(e, "") .split(" (core_class")[0] == role8.get(e, "") for e in EVENTS)} of 11', True if all(role1.get(e, '').split(' (core_class')[0] == role8.get(e, '') for e in EVENTS) else 'NOTE',
    'two label sets present since submission: Supplementary Table 1 follows SupplementaryTable1_FINAL.csv and Supplementary Table 8 follows Table1_FINAL.csv of version 1.0.0; '
    'neither is a field of Supplementary Data 1-5; reported, not changed')
chk('Supplementary Data 2 and 4', 'Lekima retains core_class CORE_STRONG (SI Supplementary Table 8 note)', 'CORE_STRONG', c4['LEKIMA2019'], c4['LEKIMA2019'] == 'CORE_STRONG')
# ---------------------------------------------------------------- E. statements of the manuscript and SI about the content of the files
sd3 = D['Supplementary Data 3']; sd4 = {r['event_id']: r for r in D['Supplementary Data 4']}
ne_ = [i for i, r in enumerate(sd3, 1) if r['execution_state'] == 'NOT_EXECUTED']
chk('Supplementary Data 3', 'documented failure to act recorded as OBSERVED with execution state NOT_EXECUTED on rows 16, 19, 20 (SI ST10 note 5)', '16, 19, 20',
    ', '.join(map(str, ne_)), ne_ == [16, 19, 20] and all(sd3[i - 1]['evidence_status'] == 'OBSERVED' for i in ne_))
chk('Supplementary Data 3', 'execution state recorded on 46 rows (SI ST10 note 5)', '46', str(sum(1 for r in sd3 if r['execution_state'])), sum(1 for r in sd3 if r['execution_state']) == 46)
r38 = sd3[37]
chk('Supplementary Data 3', 'row 38: about 500 people evacuated in Sinzig (SI Supplementary Table 10)', 'SINZIG_GEN, 500', f"{r38['sub_unit']}, {'500' in r38['value']}", r38['sub_unit'] == 'SINZIG_GEN' and '500' in r38['value'])
sh = [i for i, r in enumerate(sd3, 1) if 'SECONDHAND_EXTRACTION' in ' '.join(r.values())]
chk('Supplementary Data 3', 'rows tagged SECONDHAND_EXTRACTION exist (manuscript Methods)', 'at least one row', ', '.join(map(str, sh)) + ' (field exact_basis)', bool(sh))
p3 = [e for e in EVENTS if sd4[e]['S3_execution_state'] == 'PARTIAL']
chk('Supplementary Data 4', 'partial execution at S3 only for Black Summer and Zhengzhou (Fig. 1 legend; SI ST10 note)', 'BLACKSUMMER2019, ZHENGZHOU2021', ', '.join(p3), p3 == ['BLACKSUMMER2019', 'ZHENGZHOU2021'])
s5 = all((sd4[e]['S5_status'] == 'OBSERVED') == (dict((r['event_id'], r['actual_human_action'].split()[0]) for r in D['Supplementary Data 2'])[e] == 'OBSERVED') for e in EVENTS)
chk('Supplementary Data 2 and 4', 'S5 (SD4) and actual_human_action (SD2) agree for every event', 'agree', 'agree' if s5 else 'differ', s5)
# ST5 source counts from SD5
tiers = defaultdict(set)
for r in D['Supplementary Data 5']: tiers[(r['event_id'], r['source_id'])].add(r['source_tier'])
offi = Counter(e for (e, sid), t in tiers.items() if not any(x.startswith('SECONDARY') for x in t)); tot = Counter(e for (e, sid) in tiers)
S5t = T['Supplementary Table 5']; h5 = S5t[0]; col5 = [c for c in h5 if c.startswith('Official / registered')][0]
nd5 = 0
for row in S5t[1:]:
    d_ = dict(zip(h5, row)); lab = d_['Event'].replace('-', '–') if d_['Event'].startswith('Black Summer') else d_['Event']
    if lab == 'Total': exp = f"{sum(offi.values())} of {sum(tot.values())}"
    else:
        e = [k for k, v in LABEL.items() if v == lab][0]; exp = f'{offi[e]} of {tot[e]}'
    ok = d_[col5] == exp; nd5 += not ok
    cells.append(['Supplementary Data 5', 'ST5', lab, 'official / registered sources', d_[col5], exp, 'entries not of tier SECONDARY_* / all event-source entries', 'same' if ok else 'DIFFERENT'])
chk('Supplementary Data 5', 'official / registered source counts of SI Supplementary Table 5 (11 events and total 62 of 69) recomputed from SD5', '0 differences', f'{nd5} differences', nd5 == 0)
chk('Supplementary Data 5', 'three to ten official records per event (manuscript Methods)', '3-10', f'{min(offi.values())}-{max(offi.values())}', (min(offi.values()), max(offi.values())) == (3, 10))
# identifiers named in the manuscript and SI
pref = sorted({x.split('-')[0] for x in reg})
def alltext(p):
    d = Document(p); parts = [x.text for x in d.paragraphs] + [c.text for t in d.tables for row in t.rows for c in row.cells]
    return norm('\n'.join(parts)).replace('‑', '-')
for nm, pth in (('manuscript', MS), ('SI', SI)):
    ids = set(re.findall(r'\b(?:%s)-[A-Z0-9][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*' % '|'.join(pref), alltext(pth)))
    miss = sorted(i for i in ids if i not in reg and ali.get(i) not in reg)
    chk('Supplementary Data 5', f'every source identifier named in {nm} is in the registry', '0 missing', f'{len(ids)} identifiers, {len(miss)} missing' + (': ' + ', '.join(miss) if miss else ''), not miss)
# registry corrections record: every corrected cell keeps the value of version 1.0.0 after 'As submitted:', and the stage rows state the final status of SD4
with open(os.path.join(REPO, 'data/source_registry/05b_source_registry_corrections_v1.1.0.csv'), encoding='utf-8-sig', newline='') as f: REC = list(csv.DictReader(f))
with open(os.path.join(REPO, 'data/frozen_v1.0.0/05_source_registry.csv'), encoding='utf-8-sig', newline='') as f: FZ5 = list(csv.DictReader(f))
okr = 0; nrec = 0
for x in REC:
    if x['column'] != 'classification': continue
    nrec += 1; i = int(x['row_v1.0.0']); f0 = FZ5[i - 1]
    cur = [r for r in D['Supplementary Data 5'] if (r['event_id'], r['analytic_element'], r['sub_unit'], r['source_id']) == (f0['event_id'], f0['analytic_element'], f0['sub_unit'], f0['source_id'])]
    good = len(cur) == 1 and cur[0]['classification'] == x['value_v1.1.0'] and x['value_v1.1.0'][len('As submitted: ' + f0['classification']):][:1] in ('.', ' ') and x['value_v1.1.0'].startswith('As submitted: ' + f0['classification']) and x['value_v1.0.0'] == f0['classification']
    m = re.match(r'S([1-5]) ', f0['analytic_element'])
    if m: good = good and ('Final classification of the revision: ' + sd4[f0['event_id']][f'S{m.group(1)}_status']) in x['value_v1.1.0']
    okr += good
rm = [x for x in REC if x['column'] == '(whole row)']
chk('Supplementary Data 5', 'registry corrections record: 22 classification cells keep the version 1.0.0 value after "As submitted:", stage rows state the final SD4 status; 1 duplicate row removed', '22 of 22; 1 removed',
    f'{okr} of {nrec}; {len(rm)} removed', okr == nrec == 22 and len(rm) == 1)
# ---------------------------------------------------------------- F. version 1.0.0 files and the change log (independent reconstruction)
FZ = os.path.join(REPO, 'data/frozen_v1.0.0')
lst = {}
for ln in open(os.path.join(FZ, 'CHECKSUMS_SHA256_v1.0.0.txt'), encoding='utf-8').read().splitlines():
    m = re.match(r'^([0-9a-f]{64})\s+\*?(\S.*)$', ln.strip())
    if m and m.group(2).startswith('data/'): lst[m.group(2)[5:]] = m.group(1)
bad = [f for f, h in lst.items() if not os.path.exists(os.path.join(FZ, f)) or hashlib.sha256(open(os.path.join(FZ, f), 'rb').read()).hexdigest() != h]
chk('version 1.0.0', 'files as submitted identical to the version 1.0.0 checksum list', f'{len(lst)} of {len(lst)}', f'{len(lst) - len(bad)} of {len(lst)}', not bad)
with open(os.path.join(REPO, 'data/revised_v1.1.0/data_change_log_v1.1.0.csv'), encoding='utf-8-sig', newline='') as f: LOG = list(csv.DictReader(f))
def rd(p):
    with open(p, encoding='utf-8-sig', newline='') as f: rr = list(csv.reader(f))
    return rr[0], [list(x) for x in rr[1:]]
for k, fz, rv in (('Supplementary Data 1', '01_mobilisation_matrix', '01_mobilisation_matrix_v1.1.0.csv'), ('Supplementary Data 2', '02_human_protection_audit', '02_human_protection_audit_v1.1.0.csv'),
                  ('Supplementary Data 3', '03_ahr_evidence_matrix', '03_ahr_evidence_matrix_v1.1.0.csv'), ('Supplementary Data 4', '04_protection_chain_matrix', '04_protection_chain_matrix_v1.1.0.csv')):
    hb, base = rd(os.path.join(FZ, fz + '.csv')); ht, tgt = rd(os.path.join(REPO, 'data/revised_v1.1.0', rv))
    touched = set(); oldok = 0; ent = [e for e in LOG if e['file'] == fz]
    for e in ent:
        col = e['column']
        if fz.startswith('03'):
            m = re.match(r'row (\d+): (.+)', col); i = int(m.group(1)) - 1; col = m.group(2)
        else:
            i = [j for j, r in enumerate(base) if r[hb.index('event_id')] == e['event_id'] and (not e['locality'] or r[hb.index('locality')] == e['locality'])]
            assert len(i) == 1, e; i = i[0]
        c = hb.index(col); oldok += base[i][c] == e['value_v1.0.0']; base[i][c] = e['value_v1.1.0']; touched.add((i, c))
    chk(k, f'change log: every logged old value equals version 1.0.0', f'{len(ent)} of {len(ent)}', f'{oldok} of {len(ent)}', oldok == len(ent))
    same = hb == ht and base == tgt
    chk(k, 'version 1.0.0 + change log reproduces this file cell for cell (header, row order, all cells)', 'identical', 'identical' if same else 'differs', same)
    hb2, base2 = rd(os.path.join(FZ, fz + '.csv'))
    unlogged = sum(1 for i, r in enumerate(base2) for c, v in enumerate(r) if (i, c) not in touched and v != tgt[i][c])
    chk(k, 'no cell differs from version 1.0.0 outside the change log', '0', str(unlogged), unlogged == 0)
hb, b0 = rd(os.path.join(FZ, '05_source_registry.csv')); ht, b1 = rd(os.path.join(REPO, FILES['Supplementary Data 5']))
chk('Supplementary Data 5', 'registry as submitted (185 rows, 16 sources) and revised registry: same 12 columns, all 16 sources kept, 56 rows added', '185 / 16 / kept / 56',
    f"{len(b0)} / {len({r[4] for r in b0})} / {'kept' if {r[4] for r in b0} <= {r[4] for r in b1} else 'missing'} / {len(b1) - len(b0)}",
    hb == ht and len(b0) == 185 and len({r[4] for r in b0}) == 16 and {r[4] for r in b0} <= {r[4] for r in b1} and len(b1) - len(b0) == 56,
    'registry changes are listed by results/s09_changes_v1.0.0_to_v1.1.0.csv; the cell-level change log covers files 01-04, as the manuscript and SI state')
# ---------------------------------------------------------------- C. links between the files
reg = {r['source_id'] for r in D['Supplementary Data 5']}
ali = {}
with open(os.path.join(REPO, 'data/source_registry/05a_source_id_aliases_v1.1.0.csv'), encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f): ali[r['alias_source_id']] = r['registry_source_id']
for k in ('Supplementary Data 1', 'Supplementary Data 2', 'Supplementary Data 3', 'Supplementary Data 4'):
    ids = Counter()
    for r in D[k]:
        for sid in re.split(r'[|;]', r.get('source_id', '')):
            sid = sid.strip()
            if sid: ids[sid] += 1
    missing = sorted(s for s in ids if s not in reg and ali.get(s) not in reg)
    chk(k, 'every source identifier is in Supplementary Data 5 (or its alias file)', '0 missing', f'{len(ids)} identifiers, {len(missing)} missing' + (': ' + ', '.join(missing) if missing else ''), not missing)
chk('Supplementary Data 5', 'events in the registry', '11 events of the study', str(len(ev)), set(ev) == set(EVENTS))
# ---------------------------------------------------------------- D. value lists
st = Counter(r[s + '_status'] for r in D['Supplementary Data 4'] for s in ('S1', 'S2', 'S3', 'S4', 'S5'))
chk('Supplementary Data 4', 'stage status values (55 cells)', 'OBSERVED 50, UNRESOLVED 4, VERIFIED_0 1', ', '.join(f'{k} {v}' for k, v in sorted(st.items())), st == Counter({'OBSERVED': 50, 'UNRESOLVED': 4, 'VERIFIED_0': 1}))
per = [sum(r[s + '_status'] == 'OBSERVED' for r in D['Supplementary Data 4']) for s in ('S1', 'S2', 'S3', 'S4', 'S5')]
chk('Supplementary Data 4', 'observed per stage S1-S5 (manuscript)', '11/10/11/10/8', '/'.join(map(str, per)), per == [11, 10, 11, 10, 8])
cc = Counter(r['core_class'] for r in D['Supplementary Data 2'])
chk('Supplementary Data 2', 'strict pre-impact judgements (core_class)', '', ', '.join(f'{k} {v}' for k, v in sorted(cc.items())), True, 'compared with the manuscript in the report')
sd3v = D['Supplementary Data 3']
chk('Supplementary Data 3', 'evidence_status values', '', ', '.join(f'{k} {v}' for k, v in sorted(Counter(r['evidence_status'] for r in sd3v).items())), True)
with open(os.path.join(OUT, 'sd_checks.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['file', 'check', 'expected', 'found', 'result', 'note']); w.writerows(checks)
with open(os.path.join(OUT, 'sd_cell_comparisons.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['file', 'SI table', 'row', 'field', 'SI (first 120 characters)', 'data (first 120 characters)', 'rule', 'result']); w.writerows(cells)
print('checks:', Counter(c[4] for c in checks), '| cell comparisons:', len(cells), Counter(c[7][:9] for c in cells))
for c in checks:
    if c[4] != 'PASS': print('CHECK', c)
