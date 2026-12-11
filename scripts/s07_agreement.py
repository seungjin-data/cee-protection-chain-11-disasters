"""7-9. Inter-coder agreement: Cohen's kappa for each pair of codings, Fleiss' kappa for the three codings, and the units
on which an independent coder differed from the classification as submitted.

Classification A is the classification as submitted (data/frozen_v1.0.0). Coder entries are mapped to the category lists by the
written rule fixed before agreement was calculated (data/independent_coding/FIRST_RETURN_MAPPING_RULE_v1.0.txt); an entry that does
not correspond to a single listed category is NOT_MAPPED and excluded from the comparisons concerned, never converted.
First returns are the primary analysis; the final return of Coder B (v8) is a sensitivity analysis. The supplement of Coder C is
the coding used for Coder C ('C'), and the first return of Coder C is compared with it to show that it changed no classification."""
from common import *

def norm(v): return '' if v is None else re.sub(r'\s+', '_', str(v).strip().upper())
SCOPE = ['PARTIAL', 'SOME', 'MANY', 'MULTIPLE', 'MOST', 'PARTS', 'LIMITED']
def mapv(raw, opts):
    """Mapping rule R1-R2 / N1-N4 (strict reading) for evidence status and discontinuity entries."""
    if raw is None or str(raw).strip() == '': return 'MISSING'
    n = norm(raw)
    if n in opts: return n                                                   # R1 exact category
    u = str(raw).strip().upper()
    for t in sorted(opts, key=len, reverse=True):                            # R2 category followed by a bracketed note
        mm = re.match(r'^' + t.replace('_', r'[ _]') + r'\s*(\((.*)\))?$', u, re.S)
        if mm:
            if any(re.search(r'\b' + w + r'\b', mm.group(2) or '') for w in SCOPE): return 'NOT_MAPPED'   # N4 scope qualifier
            return t
    return 'NOT_MAPPED'                                                      # N1-N3 several, none or qualified categories
ES = EVIDENCE_STATUS
BR = TRANSITIONS + ['CONNECTED_CHAIN', 'NO_ASSIGNMENT']

def load(name):
    d = collections.defaultdict(dict)
    for r in read_csv(os.path.join(CODING, name + '.csv')): d[(r['sheet'], r['unit_id'])][r['column']] = r['value']
    return d
inst = load('blank_instrument_unit_list')
units_s = sorted(u for (s, u) in inst if s == 'Coding_S1-S5')
units_b = sorted(u for (s, u) in inst if s == 'Coding_Break')
assert len(units_s) == 55 and len(units_b) == 11
# classification as submitted
m0 = event_matrix('submitted')
A = {}
for u in units_s:
    x = inst[('Coding_S1-S5', u)]; A[('S', u)] = m0[x['event_id']][x['stage'] + '_status']
for u in units_b:
    A[('B', u)] = parse_break(m0[inst[('Coding_Break', u)]['event_id']]['break_stage'])[0]
CODERS = {'B_first': 'coder_B_first_return', 'B_v8': 'coder_B_final_return_v8', 'C_first': 'coder_C_first_return', 'C': 'coder_C_supplement'}
V = {'A': A}
for k, f in CODERS.items():
    d = load(f); V[k] = {}
    for u in units_s: V[k][('S', u)] = mapv(d[('Coding_S1-S5', u)].get('evidence_status'), ES)
    for u in units_b: V[k][('B', u)] = mapv(d[('Coding_Break', u)].get('primary_discontinuity'), BR)
bad = lambda x: x in ('NOT_MAPPED', 'MISSING')
res = []; fl = []; EXACT = {}
PAIRS = [('A', 'B_first'), ('A', 'C'), ('B_first', 'C'), ('A', 'B_v8'), ('B_v8', 'C'), ('B_first', 'B_v8'), ('C_first', 'C')]
for var, units, key in (('stage evidence status (55 cells)', units_s, 'S'), ('primary discontinuity (11 events)', units_b, 'B')):
    for a, b in PAIRS:
        pairs = [(V[a][(key, u)], V[b][(key, u)]) for u in units if not bad(V[a][(key, u)]) and not bad(V[b][(key, u)])]
        k = cohen_kappa(pairs)
        res.append([var, a, b, k['n'], k['agree'], fmt(k['po'], 4), fmt(k['pe'], 4), fmt(k['kappa'], 4), fmt(k['kappa'], 2),
                    'primary' if (a, b) in PAIRS[:3] else 'sensitivity / check'])
        EXACT[(var, a, b)] = k
    for lab, trio in (('A, B_first, C (primary)', ('A', 'B_first', 'C')), ('A, B_v8, C (sensitivity)', ('A', 'B_v8', 'C'))):
        rows = [[V[x][(key, u)] for x in trio] for u in units]; ok = [r for r in rows if not any(bad(x) for x in r)]
        f = fleiss_kappa(ok)
        fl.append([var, lab, f['N'], f['all_agree'], fmt(f['Pbar'], 4), fmt(f['Pe'], 4), fmt(f['kappa'], 4), fmt(f['kappa'], 2)])
write_csv(os.path.join(RESULTS, 's07_cohen_kappa.csv'), ['variable', 'coding_1', 'coding_2', 'n_compared', 'agreements', 'raw_agreement', 'expected_agreement', 'kappa', 'kappa_2dp', 'role'], res)
write_csv(os.path.join(RESULTS, 's07_fleiss_kappa.csv'), ['variable', 'codings', 'n_units_compared', 'all_three_agree', 'mean_pairwise_agreement', 'expected_agreement', 'kappa', 'kappa_2dp'], fl)
# units on which a coder (first return of B, final return of B, or C) differed from the submitted classification
diff = []
for key, units, sheet in (('S', units_s, 'Coding_S1-S5'), ('B', units_b, 'Coding_Break')):
    for u in units:
        who = [k for k in ('B_first', 'B_v8', 'C') if V[k][(key, u)] != A[(key, u)]]
        if who:
            x = inst[(sheet, u)]
            diff.append([u, x['event_id'], x.get('stage', 'primary discontinuity'), A[(key, u)], V['B_first'][(key, u)], V['B_v8'][(key, u)], V['C'][(key, u)], ' '.join(who),
                         'yes' if who == ['B_v8'] else 'no'])
write_csv(os.path.join(RESULTS, 's07_differing_units.csv'), ['unit_id', 'event_id', 'stage_or_variable', 'submitted', 'B_first', 'B_v8', 'C', 'differing_codings', 'final_return_of_B_only'], diff)
# cause and decision of the examination of the differing units (Supplementary Table 4), tallied for Fig. 4c
ex = read_csv(os.path.join(CODING, 'examination_of_25_differing_units.csv'))
def cause(s):
    for k, v in (('Error', 'Error in the submitted value'), ('Interpretation', 'Difference of interpretation'), ('Omission', 'Omission in the evidence dossier'),
                 ('Not established', 'Not established'), ('Coding instructions', 'Deficiency of the coding instructions')):
        if s.startswith(k): return v
    raise ValueError(s)
tab = collections.Counter()
for r in ex:
    dec = 'corrected' if r['Decision'].startswith('Corrected') else ('retained, final return of Coder B only' if 'final return only' in r['Cause of the difference'] else 'retained')
    tab[(cause(r['Cause of the difference']), dec)] += 1
write_csv(os.path.join(RESULTS, 's07_examination_by_cause.csv'), ['cause', 'decision', 'units'], [[c, d, n] for (c, d), n in sorted(tab.items())])
# ---- Supplementary Table 3: rows reproduced from the same codings and compared with the table text ----
def pct(x): return f'{100 * x:.1f}%'
def k3(x): return f'{x:.3f}'
CK = {(r[0], r[1], r[2]): r for r in res}
def crow(var, a, b, label):
    k = EXACT[(var, a, b)]
    return [label, str(k['n']), str(k['agree']), pct(k['po']), k3(k['kappa']) + ' (Cohen)']
FL = {(r[0], r[1]): r for r in fl}
def frow(var, codings, label, tie):
    units = units_s if var.startswith('stage') else units_b; key = 'S' if var.startswith('stage') else 'B'
    trio = ('A', 'B_first', 'C') if 'primary' in codings else ('A', 'B_v8', 'C')
    rows_ = [[V[x][(key, u)] for x in trio] for u in units]; ok = [r for r in rows_ if not any(bad(x) for x in r)]
    f = fleiss_kappa(ok); two = sum(len(set(r)) == 2 for r in ok); diff3 = sum(len(set(r)) == 3 for r in ok)
    agree = f"{f['all_agree']} unanimous; {two} two agree" + (f'; {diff3} all differ' if tie else '')
    return [label, str(f['N']), agree, pct(f['Pbar']) + ' (mean pairwise)', k3(f['kappa']) + ' (Fleiss)']
VS, VB = 'stage evidence status (55 cells)', 'primary discontinuity (11 events)'
rep3 = [crow(VS, 'A', 'B_first', 'Submitted - Coder B'), crow(VS, 'A', 'C', 'Submitted - Coder C'), crow(VS, 'B_first', 'C', 'Coder B - Coder C'),
        frow(VS, 'A, B_first, C (primary)', 'Three codings', True),
        crow(VS, 'A', 'B_v8', 'Submitted - Coder B, final return'), frow(VS, 'A, B_v8, C (sensitivity)', 'Three codings with the final return', False),
        crow(VB, 'A', 'B_first', 'Submitted - Coder B'), crow(VB, 'A', 'C', 'Submitted - Coder C'), crow(VB, 'B_first', 'C', 'Coder B - Coder C'),
        frow(VB, 'A, B_first, C (primary)', 'Three codings', True), crow(VB, 'A', 'B_v8', 'Submitted - Coder B, final return')]
# off-list entry of Coder C (Osong) read as the nearest listed category
rows_ = [[V['A'][('B', u)], V['B_first'][('B', u)], 'PROTECTIVE_ACTION_SPECIFICATION' if V['C'][('B', u)] == 'NOT_MAPPED' else V['C'][('B', u)]] for u in units_b]
f = fleiss_kappa(rows_); rep3.append(['Three codings; the off-list entry of Coder C read as the nearest listed category', str(f['N']), f"{f['all_agree']} unanimous", '-', k3(f['kappa']) + ' (Fleiss)'])
six = [u for u in units_b if A[('B', u)] in TRANSITIONS + ['CONNECTED_CHAIN']]
EV = {u: inst[('Coding_Break', u)]['event'] if 'event' in inst[('Coding_Break', u)] else u for u in units_b}
for k, label in (('B_first', 'Coder B, first return'), ('B_v8', 'Coder B, final return')):
    hit = sorted([u for u in six if V[k][('B', u)] == A[('B', u)]], key=lambda u: EVENT_ORDER.index(inst[('Coding_Break', u)]['event_id']))
    rep3.append([label, str(len(six)), f"{len(hit)} ({', '.join(EV[u].split()[0] for u in hit)})", '-', '-'])
ref3 = [r for r in read_csv(os.path.join(REFERENCE, 'SupplementaryTable3_SI_v0.28.csv')) if r['Comparison'] != r['n']]
refd = {}
for r in ref3: refd.setdefault(r['Comparison'], []).append([r['Comparison'], r['n'], r['Agreements'], r['Raw agreement'], r['Kappa']])
used = collections.Counter(); mism3 = []
for r in rep3:
    i = used[r[0]]; used[r[0]] += 1; ref = refd.get(r[0], [])
    if i >= len(ref) or ref[i] != r: mism3.append([' | '.join(r), ' | '.join(ref[i]) if i < len(ref) else 'not in table'])
write_csv(os.path.join(RESULTS, 's07_supplementary_table3_reproduced.csv'), ['comparison', 'n', 'agreements', 'raw_agreement', 'kappa'], rep3)
write_csv(os.path.join(RESULTS, 's07_comparison_with_SupplementaryTable3.csv'), ['reproduced', 'supplementary_table_3'], mism3)
print('Supplementary Table 3 rows reproduced:', len(rep3), '| differing from the table:', len(mism3)); [print('  ', m) for m in mism3]
print('Cohen kappa (first returns):')
for r in res[:3] + res[7:10]: print('  ', r[0], r[1], 'vs', r[2], 'n', r[3], 'agree', r[4], 'kappa', r[7])
print('Fleiss kappa:'); [print('  ', r[0], r[1], 'N', r[2], 'kappa', r[6]) for r in fl]
print('differing units:', len(diff), '| examination record units:', len(ex), '| by decision:', dict(collections.Counter(k[1] for k in tab.elements())))
