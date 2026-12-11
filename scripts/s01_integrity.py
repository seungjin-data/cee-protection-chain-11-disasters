"""1. Data structure and integrity checks.
- the files of data/frozen_v1.0.0 are identical to the deposited version 1.0.0 (its own checksum list);
- row and column counts, required columns and permitted values of the analytical files;
- the same 11 events in every event-level file; 15 event-locality records; 82 Ahr rows; 90 Table 2 cells;
- the version 1.0.0 files 01-04 with the change log applied reproduce the version 1.1.0 files 01-04 cell for cell."""
import os, sys, re
from common import *

problems = []; out = []
def check(cond, msg):
    out.append(('PASS' if cond else 'FAIL', msg))
    if not cond: problems.append(msg)

# v1.0.0 checksums
lines = open(os.path.join(FROZEN, 'CHECKSUMS_SHA256_v1.0.0.txt'), encoding='utf-8').read().splitlines()
listed = {}
for ln in lines:
    m = re.match(r'^([0-9a-f]{64})\s+\*?(\S.*)$', ln.strip())
    if m: listed[m.group(2)] = m.group(1)
for rel, h in listed.items():
    if rel.startswith('data/'):
        p = os.path.join(FROZEN, rel[5:])
        check(os.path.exists(p) and sha256(p) == h, f'frozen file identical to v1.0.0 checksum: {rel}')

SCHEMA14 = ['event_id', 'sub_unit', 'variable', 'value', 'time_start', 'time_end', 'time_precision', 'evidence_status',
            'execution_state', 'actionability_scope', 'directive_strength', 'source_id', 'source_section', 'exact_basis']
for label, rows01, rows02, rows03, rows04, rows05 in (
        ('v1.0.0', frozen('01_mobilisation_matrix.csv'), frozen('02_human_protection_audit.csv'), frozen('03_ahr_evidence_matrix.csv'),
         frozen('04_protection_chain_matrix.csv'), frozen('05_source_registry.csv')),
        ('v1.1.0', revised('01_mobilisation_matrix_v1.1.0.csv'), revised('02_human_protection_audit_v1.1.0.csv'), revised('03_ahr_evidence_matrix_v1.1.0.csv'),
         revised('04_protection_chain_matrix_v1.1.0.csv'), read_csv(os.path.join(REGISTRY, '05_source_registry_v1.1.0.csv')))):
    check(len(rows04) == 11 and sorted(r['event_id'] for r in rows04) == sorted(EVENT_ORDER), f'{label} 04: 11 events')
    check(len({r['country'] for r in rows04}) == 9, f'{label} 04: 9 countries')
    for r in rows04:
        for s in STAGES:
            check(r[s + '_status'] in EVIDENCE_STATUS, f'{label} 04 {r["event_id"]} {s}_status permitted value')
    check(len(rows02) == 11 and sorted(r['event_id'] for r in rows02) == sorted(EVENT_ORDER), f'{label} 02: 11 events')
    check(len(rows01) == 15 and set(r['event_id'] for r in rows01) == set(EVENT_ORDER), f'{label} 01: 15 event-locality records covering the 11 events')
    check(len(rows03) == 82 and list(rows03[0].keys()) == SCHEMA14, f'{label} 03: 82 Ahr rows in the 14-field schema')
    check(all(r['evidence_status'] in EVIDENCE_STATUS for r in rows03), f'{label} 03: evidence_status permitted values')
    check(all(r['event_id'] in EVENT_ORDER for r in rows05), f'{label} 05: registry event ids are among the 11 events')
    # S5 of the event matrix and actual_human_action of the human-protection audit describe the same construct
    a2 = {r['event_id']: r['actual_human_action'].split()[0] for r in rows02}
    check(all((r['S5_status'] == 'OBSERVED') == (a2[r['event_id']] == 'OBSERVED') for r in rows04), f'{label}: S5 (04) and actual_human_action (02) agree for every event')
t2 = revised('table2_cell_attribution_v1.1.0.csv')
check(len(t2) == 90 and all(r['symbol'] in ('●', '●†', '○') for r in t2), 'Table 2: 90 cells with permitted symbols')
check(len({r['event_and_locality'] for r in t2}) == 15, 'Table 2: 15 event-locality rows')
for name in ('coder_B_first_return', 'coder_B_final_return_v8', 'coder_C_first_return', 'coder_C_supplement', 'blank_instrument_unit_list'):
    rows = read_csv(os.path.join(CODING, name + '.csv'))
    units = {r['unit_id'] for r in rows if r['sheet'] == 'Coding_S1-S5'}
    check(len(units) == 55, f'independent coding {name}: 55 stage units')

# change log: version 1.0.0 + log == version 1.1.0 (files 01-04)
LOGROWS = read_csv(os.path.join(REVISED, 'data_change_log_v1.1.0.csv'))
PAIRS = {'01_mobilisation_matrix': ('01_mobilisation_matrix.csv', '01_mobilisation_matrix_v1.1.0.csv', 'locality'),
         '02_human_protection_audit': ('02_human_protection_audit.csv', '02_human_protection_audit_v1.1.0.csv', None),
         '03_ahr_evidence_matrix': ('03_ahr_evidence_matrix.csv', '03_ahr_evidence_matrix_v1.1.0.csv', None),
         '04_protection_chain_matrix': ('04_protection_chain_matrix.csv', '04_protection_chain_matrix_v1.1.0.csv', None)}
for name, (fz, rv, lk) in PAIRS.items():
    base = frozen(fz); target = revised(rv); entries = [e for e in LOGROWS if e['file'] == name]; old_ok = True
    for e in entries:
        col = e['column']
        if name == '03_ahr_evidence_matrix':
            m = re.match(r'row (\d+): (.+)', col); row = base[int(m.group(1)) - 1]; col = m.group(2)
        else:
            row = [r for r in base if r['event_id'] == e['event_id'] and (lk is None or r[lk] == e['locality'])][0]
        old_ok &= row[col] == e['value_v1.0.0']; row[col] = e['value_v1.1.0']
    check(old_ok, f'change log {name}: every logged old value equals version 1.0.0 ({len(entries)} entries)')
    check(base == target, f'change log {name}: version 1.0.0 + log reproduces version 1.1.0 cell for cell')
write_csv(os.path.join(RESULTS, 's01_integrity_checks.csv'), ['result', 'check'], out)
print(f'integrity checks: {len(out)} run, {len(problems)} failed')
for p in problems: print('  FAIL', p)
sys.exit(1 if problems else 0)
