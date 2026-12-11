"""Shared paths and helpers for the analysis scripts of CEE_Repository_v1.1.0.

The scripts process evidence that had already been classified by the author from official documents.
They do not read, search or classify any official document, and they do not generate the classifications.
"""
import csv, hashlib, json, os, re, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FROZEN = os.path.join(ROOT, 'data', 'frozen_v1.0.0')
REVISED = os.path.join(ROOT, 'data', 'revised_v1.1.0')
CODING = os.path.join(ROOT, 'data', 'independent_coding')
REGISTRY = os.path.join(ROOT, 'data', 'source_registry')
RESULTS = os.path.join(ROOT, 'results')
TABLES = os.path.join(ROOT, 'tables')
FIGURES = os.path.join(ROOT, 'figures')
REFERENCE = os.path.join(ROOT, 'tables', 'reference')
for d in (RESULTS, TABLES, FIGURES): os.makedirs(d, exist_ok=True)

STAGES = ['S1', 'S2', 'S3', 'S4', 'S5']
EVIDENCE_STATUS = ['OBSERVED', 'VERIFIED_0', 'UNRESOLVED']
EVENT_ORDER = ['WJAPAN2018', 'HAGIBIS2019', 'LEKIMA2019', 'BLACKSUMMER2019', 'ZHENGZHOU2021', 'AHR2021',
               'BCHEAT2021', 'OSONG2023', 'MAUI2023', 'VALENCIA2024', 'BLATTEN2025']

def sha256(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()

def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(header); w.writerows(rows)

def frozen(name):  return read_csv(os.path.join(FROZEN, name))
def revised(name): return read_csv(os.path.join(REVISED, name))

def event_matrix(version):
    """Event-level S1-S5 matrix: 'submitted' = deposited v1.0.0, 'corrected' = v1.1.0."""
    rows = frozen('04_protection_chain_matrix.csv') if version == 'submitted' else revised('04_protection_chain_matrix_v1.1.0.csv')
    d = {r['event_id']: r for r in rows}
    assert sorted(d) == sorted(EVENT_ORDER), 'event list differs'
    return d

# ---- discontinuity categories, as recorded in break_stage of the event matrix ----
PRIMARY_CODES = {
    'S2/T_public_authoritative_warning_inadequacy': 'PUBLIC_DELIVERY_OF_ACTIONABLE_INFORMATION',
    'S3_institutional_activation_delay': 'INSTITUTIONAL_ACTIVATION',
    'S4_protective_action_specification_deficit': 'PROTECTIVE_ACTION_SPECIFICATION',
    'S4_protective_action_execution': 'PROTECTIVE_ACTION_EXECUTION',
    'S4_to_S5_incomplete_protection_conversion': 'CONVERSION_TO_HUMAN_ACTION',
    'S4_to_S5_evacuation_coordination_conversion': 'CONVERSION_TO_HUMAN_ACTION'}
TRANSITIONS = ['PUBLIC_DELIVERY_OF_ACTIONABLE_INFORMATION', 'INSTITUTIONAL_ACTIVATION', 'PROTECTIVE_ACTION_SPECIFICATION',
               'PROTECTIVE_ACTION_EXECUTION', 'CONVERSION_TO_HUMAN_ACTION']

def parse_break(s):
    """Return (primary, secondary) from break_stage. primary is a transition, CONNECTED_CHAIN or NO_ASSIGNMENT."""
    s = s.strip()
    if s == 'UNRESOLVED': return 'NO_ASSIGNMENT', None
    if s.startswith('none'): return 'CONNECTED_CHAIN', None
    m = re.match(r'primary=(\S+)\s*\|\s*secondary=(\S+)', s)
    if m: return PRIMARY_CODES[m.group(1)], PRIMARY_CODES[m.group(2)]
    return PRIMARY_CODES[re.sub(r'\s*\(.*\)$', '', s)], None

# ---- agreement statistics ----
def cohen_kappa(pairs):
    n = len(pairs)
    if n == 0: return dict(n=0, agree=0, po=None, pe=None, kappa=None)
    agree = sum(a == b for a, b in pairs); po = agree / n
    ca = collections.Counter(a for a, _ in pairs); cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return dict(n=n, agree=agree, po=po, pe=pe, kappa=None if abs(1 - pe) < 1e-12 else (po - pe) / (1 - pe))

def fleiss_kappa(rows):
    N = len(rows); n = len(rows[0]); cats = sorted({x for r in rows for x in r})
    pj = {c: sum(r.count(c) for r in rows) / (N * n) for c in cats}
    Pi = [(sum(r.count(c) ** 2 for c in cats) - n) / (n * (n - 1)) for r in rows]
    Pbar = sum(Pi) / N; Pe = sum(p * p for p in pj.values())
    return dict(N=N, all_agree=sum(len(set(r)) == 1 for r in rows), Pbar=Pbar, Pe=Pe,
                kappa=None if abs(1 - Pe) < 1e-12 else (Pbar - Pe) / (1 - Pe))

def fmt(x, nd=2):
    return '' if x is None else f'{x:.{nd}f}'
