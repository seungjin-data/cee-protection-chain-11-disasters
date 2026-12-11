"""13. Supplementary outputs and comparison of the computed results with the values reported in the manuscript
(verification/expected_values.json). A difference is reported and the script exits with status 1; no reported value is
changed by this script."""
import json, sys
from common import *

E = json.load(open(os.path.join(ROOT, 'verification', 'expected_values.json'), encoding='utf-8'))
got = {}
m1 = event_matrix('corrected')
got['events'] = len(m1); got['countries'] = len({m1[e]['country'] for e in EVENT_ORDER})
got['event_locality_records'] = len(revised('01_mobilisation_matrix_v1.1.0.csv'))
sc = read_csv(os.path.join(RESULTS, 's02_stage_counts.csv'))
got['observed_by_stage_corrected'] = [int(r['OBSERVED']) for r in sc if r['version'] == 'corrected' and r['stage'] in STAGES]
got['observed_by_stage_submitted'] = [int(r['OBSERVED']) for r in sc if r['version'] == 'submitted' and r['stage'] in STAGES]
t = [r for r in sc if r['version'] == 'corrected' and r['stage'] == 'all 55 cells'][0]
got['stage_cells_observed_unresolved_nonexecution'] = [int(t['OBSERVED']), int(t['UNRESOLVED']), int(t['VERIFIED_0'])]
dc = [r for r in read_csv(os.path.join(RESULTS, 's06_discontinuities.csv')) if r['version'] == 'corrected'][0]
got['primary_connected_none'] = [int(dc['primary_discontinuities']), int(dc['connected_chain']), int(dc['no_assignment'])]
t2 = [r for r in read_csv(os.path.join(RESULTS, 's04_table2_tally.csv')) if r['operational_state'] == 'all 90 cells'][0]
got['table2_symbols'] = [int(v) for k, v in t2.items() if k != 'operational_state']
ck = {(r['variable'], r['coding_1'], r['coding_2']): r['kappa_2dp'] for r in read_csv(os.path.join(RESULTS, 's07_cohen_kappa.csv'))}
VS = 'stage evidence status (55 cells)'; VB = 'primary discontinuity (11 events)'
got['cohen_kappa_stages'] = [ck[(VS, 'A', 'B_first')], ck[(VS, 'A', 'C')], ck[(VS, 'B_first', 'C')]]
got['cohen_kappa_discontinuity'] = [ck[(VB, 'A', 'B_first')], ck[(VB, 'A', 'C')], ck[(VB, 'B_first', 'C')]]
fk = {(r['variable'], r['codings']): r['kappa_2dp'] for r in read_csv(os.path.join(RESULTS, 's07_fleiss_kappa.csv'))}
got['fleiss_kappa_stages'] = fk[(VS, 'A, B_first, C (primary)')]; got['fleiss_kappa_discontinuity'] = fk[(VB, 'A, B_first, C (primary)')]
got['differing_units'] = len(read_csv(os.path.join(RESULTS, 's07_differing_units.csv')))
pi = [r for r in read_csv(os.path.join(RESULTS, 's05_preimpact_counts.csv')) if r['version'] == 'corrected'][0]
got['strict_preimpact_yes_events'] = pi['events_YES'].split()
got['strict_preimpact_yes_locality_no_unresolved'] = [int(pi['YES']), int(pi['LOCALITY_DEPENDENT']), int(pi['NO']), int(pi['UNRESOLVED'])]
got['table1_cells_differing_from_manuscript'] = len(read_csv(os.path.join(RESULTS, 's03_table1_comparison.csv')))
got['table2_cells_differing_from_manuscript'] = len(read_csv(os.path.join(RESULTS, 's04_table2_comparison.csv')))
got['supplementary_table_1_classification_cells_differing'] = len(read_csv(os.path.join(RESULTS, 's05_comparison_with_SupplementaryTable1.csv')))
got['leave_one_out_rows_differing_from_supplementary_table_6'] = len(read_csv(os.path.join(RESULTS, 's08_comparison_with_SupplementaryTable6.csv')))
rows = []; bad = 0
for k, v in E['values'].items():
    ok = got.get(k) == v; bad += not ok
    rows.append([k, json.dumps(v, ensure_ascii=False), json.dumps(got.get(k), ensure_ascii=False), 'MATCH' if ok else 'DIFFERENT'])
write_csv(os.path.join(RESULTS, 's11_reported_values_check.csv'), ['quantity', 'reported_in_manuscript', 'computed', 'result'], rows)
for r in rows: print(f'{r[3]:9s} {r[0]}: reported {r[1]} computed {r[2]}')
print(f'{len(rows) - bad} of {len(rows)} reported values reproduced')
sys.exit(1 if bad else 0)
