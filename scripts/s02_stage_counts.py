"""2. S1-S5 stage counts by evidence status, as submitted (v1.0.0) and corrected (v1.1.0), and the total over the 55 stage cells."""
from common import *

rows = []; summary = {}
for version in ('submitted', 'corrected'):
    m = event_matrix(version); tot = collections.Counter()
    for s in STAGES:
        c = collections.Counter(m[e][s + '_status'] for e in EVENT_ORDER); tot += c
        rows.append([version, s, c['OBSERVED'], c['VERIFIED_0'], c['UNRESOLVED']])
    rows.append([version, 'all 55 cells', tot['OBSERVED'], tot['VERIFIED_0'], tot['UNRESOLVED']])
    summary[version] = {s: dict(collections.Counter(m[e][s + '_status'] for e in EVENT_ORDER)) for s in STAGES}
write_csv(os.path.join(RESULTS, 's02_stage_counts.csv'), ['version', 'stage', 'OBSERVED', 'VERIFIED_0', 'UNRESOLVED'], rows)
# cells that differ between the two versions
m0, m1 = event_matrix('submitted'), event_matrix('corrected'); diff = []
for e in EVENT_ORDER:
    for s in STAGES:
        for col in (s + '_status', s + '_execution_state'):
            if col in m0[e] and m0[e][col] != m1[e][col]: diff.append([e, col, m0[e][col], m1[e][col]])
write_csv(os.path.join(RESULTS, 's02_stage_cells_changed.csv'), ['event_id', 'column', 'submitted', 'corrected'], diff)
for r in rows: print(*r, sep='\t')
print('changed status cells:', sum(1 for d in diff if d[1].endswith('_status')))
