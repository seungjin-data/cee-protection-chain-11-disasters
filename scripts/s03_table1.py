"""3. Table 1 reproduced from the corrected event matrix (v1.1.0).
Stage cells: evidence status, with '(partial)' where the execution state is PARTIAL and 'Documented non-execution' for VERIFIED_0.
Event, hazard and break labels are display text (data/revised_v1.1.0/display_labels_v1.1.0.csv); the break label is checked
against the break category parsed from break_stage. The result is compared cell by cell with the text of Table 1 in the manuscript."""
from common import *

LBL = {r['event_id']: r for r in revised('display_labels_v1.1.0.csv')}
m = event_matrix('corrected')
BREAK_WORDS = {'PUBLIC_DELIVERY_OF_ACTIONABLE_INFORMATION': 'S2', 'INSTITUTIONAL_ACTIVATION': 'S3', 'PROTECTIVE_ACTION_SPECIFICATION': 'specification',
               'PROTECTIVE_ACTION_EXECUTION': 'execution', 'CONVERSION_TO_HUMAN_ACTION': 'S5', 'CONNECTED_CHAIN': 'Connected chain', 'NO_ASSIGNMENT': 'No break assigned'}
def cell(r, s):
    st, ex = r[s + '_status'], r.get(s + '_execution_state', '')
    if st == 'VERIFIED_0': return 'Documented non-execution'
    if st == 'UNRESOLVED': return 'Unresolved'
    return 'Observed (partial)' if ex == 'PARTIAL' else 'Observed'
rows = []
for e in EVENT_ORDER:
    r = m[e]; prim, _ = parse_break(r['break_stage'])
    assert BREAK_WORDS[prim] in LBL[e]['break_label'], (e, prim, LBL[e]['break_label'])
    rows.append([LBL[e]['event_label'], LBL[e]['hazard_label']] + [cell(r, s) for s in STAGES] + [LBL[e]['break_label']])
hdr = ['Event', 'Hazard', 'S1', 'S2', 'S3', 'S4', 'S5', 'Break or connected status']
write_csv(os.path.join(TABLES, 'Table1_reproduced.csv'), hdr, rows)
ref = read_csv(os.path.join(REFERENCE, 'Table1_manuscript_v0.41.csv'))
mism = [(i, h, rows[i][j], ref[i][h]) for i in range(11) for j, h in enumerate(hdr) if rows[i][j] != ref[i][h]]
write_csv(os.path.join(RESULTS, 's03_table1_comparison.csv'), ['row', 'column', 'reproduced', 'manuscript'], mism)
print(f'Table 1: {len(rows)} rows x {len(hdr)} columns; cells differing from the manuscript: {len(mism)}')
for x in mism: print('  ', x)
