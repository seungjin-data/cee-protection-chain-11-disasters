"""10-11. Leave-one-event-out check and comparison of the classification as submitted with the corrected classification.
Each event is removed in turn; stage counts (observed), discontinuity counts and five descriptive statements are recomputed
for both versions. No significance test is involved.
Statement definitions: S5 is the least often observed stage when its observed count is not above that of any other stage;
upstream stages are observed at least as often as downstream stages when the mean observed share of S1-S3 is at least
the mean observed share of S4-S5."""
from common import *

M = {v: event_matrix(v) for v in ('submitted', 'corrected')}
def summary(m, events):
    obs = {s: sum(m[e][s + '_status'] == 'OBSERVED' for e in events) for s in STAGES}
    prim = [parse_break(m[e]['break_stage'])[0] for e in events]
    disc = [p for p in prim if p in TRANSITIONS]
    return dict(n=len(events), obs=obs, disc=len(disc), distinct=len(set(disc)), connected=prim.count('CONNECTED_CHAIN'), none=prim.count('NO_ASSIGNMENT'),
                st1=all(m[e]['S1_status'] == 'OBSERVED' and m[e]['S3_status'] == 'OBSERVED' for e in events),
                st2=obs['S5'] <= min(obs[s] for s in STAGES[:4]),
                st3=round(sum(obs[s] for s in STAGES[:3]) / 3 / len(events), 4) >= round((obs['S4'] + obs['S5']) / 2 / len(events), 4),
                st4=len(disc) == len(set(disc)),
                st5=prim.count('CONNECTED_CHAIN') > 0)
rows = []; holds = collections.Counter()
for excl in [None] + EVENT_ORDER:
    ev = [e for e in EVENT_ORDER if e != excl]
    s0, s1 = summary(M['submitted'], ev), summary(M['corrected'], ev)
    cell = lambda s: str(s1['obs'][s]) + ('' if s0['obs'][s] == s1['obs'][s] else f' [{s0["obs"][s]}]')
    rows.append(['None (all 11)' if excl is None else excl, s1['n']] + [cell(s) for s in STAGES] + [s1['disc'], s1['distinct'], s1['connected'], s1['none']])
    if excl is not None:
        for k in ('st1', 'st2', 'st3', 'st4', 'st5'):
            holds[('submitted', k)] += s0[k]; holds[('corrected', k)] += s1[k]
write_csv(os.path.join(RESULTS, 's08_leave_one_event_out.csv'),
          ['event_excluded', 'n', 'S1', 'S2', 'S3', 'S4', 'S5', 'discontinuities', 'distinct_transitions', 'connected_chain', 'no_assignment'], rows)
full = {v: summary(M[v], EVENT_ORDER) for v in M}
NAMES = {'st1': 'S1 and S3 observed in every event', 'st2': 'S5 the least often observed stage', 'st3': 'Upstream stages (S1-S3) observed at least as often as downstream stages (S4-S5), mean share',
         'st4': 'Each discontinuity at a different transition', 'st5': 'A connected chain present'}
cmp = [[NAMES[k], 'Holds' if full['submitted'][k] else 'Does not hold', 'Holds' if full['corrected'][k] else 'Does not hold',
        f"{holds[('submitted', k)]} of 11 (submitted); {holds[('corrected', k)]} of 11 (corrected)"] for k in NAMES]
write_csv(os.path.join(RESULTS, 's08_submitted_vs_corrected_statements.csv'), ['statement', 'as_submitted', 'corrected', 'holds_in_exclusion_sets'], cmp)
# comparison with Supplementary Table 6 (bracketed values = as submitted)
ref = read_csv(os.path.join(REFERENCE, 'SupplementaryTable6_SI_v0.28.csv'))
LAB = {r['event_id']: r['event_label'] for r in revised('display_labels_v1.1.0.csv')}
mism = []
for i, r in enumerate(rows):
    rr = ref[i]; label = 'None (all 11)' if i == 0 else LAB[r[0]].replace('–', '-').replace('Ahr valley', 'Ahr valley')
    vals = [str(x) for x in r[1:]]; refv = [rr[k] for k in ['n', 'S1', 'S2', 'S3', 'S4', 'S5', 'Discontinuities', 'Distinct transitions', 'Connected chain', 'No assignment']]
    if vals != refv: mism.append([i, rr['Event excluded'], vals, refv])
write_csv(os.path.join(RESULTS, 's08_comparison_with_SupplementaryTable6.csv'), ['row', 'event_excluded', 'reproduced', 'supplementary_table_6'], mism)
for r in rows: print(*r, sep='\t')
for c in cmp: print(*c, sep=' | ')
print('rows differing from Supplementary Table 6:', len(mism))
