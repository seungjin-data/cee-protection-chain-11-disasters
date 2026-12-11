"""6. Primary and secondary discontinuity locations from break_stage (unchanged between v1.0.0 and v1.1.0).
Secondary discontinuities are listed but not added to the primary counts."""
from common import *

rows = []
for version in ('submitted', 'corrected'):
    m = event_matrix(version)
    prim = {e: parse_break(m[e]['break_stage'])[0] for e in EVENT_ORDER}
    sec = {e: parse_break(m[e]['break_stage'])[1] for e in EVENT_ORDER}
    c = collections.Counter(prim.values())
    n_disc = sum(c[t] for t in TRANSITIONS)
    rows.append([version, n_disc, sum(1 for t in TRANSITIONS if c[t]), c['CONNECTED_CHAIN'], c['NO_ASSIGNMENT'], sum(1 for v in sec.values() if v),
                 '; '.join(f'{e}={prim[e]}' + (f' (secondary {sec[e]})' if sec[e] else '') for e in EVENT_ORDER)])
write_csv(os.path.join(RESULTS, 's06_discontinuities.csv'),
          ['version', 'primary_discontinuities', 'distinct_transitions', 'connected_chain', 'no_assignment', 'secondary_discontinuities', 'by_event'], rows)
assert event_matrix('submitted')['AHR2021']['break_stage'] == event_matrix('corrected')['AHR2021']['break_stage']
for r in rows: print(*r[:6], sep='\t')
