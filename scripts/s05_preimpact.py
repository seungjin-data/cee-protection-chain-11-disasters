"""5. Strict pre-impact protection judgement (exposure_before_local_impact), as submitted and corrected.
YES requires all three elements of the human-protection evidence gate; the judgement itself was recorded by the author."""
import re
from common import *

def norm(v):
    v = v.strip().upper()
    for k in ('LOCALITY_DEPENDENT', 'UNRESOLVED', 'YES', 'NO'):
        if v.startswith(k): return k
    raise ValueError(v)
rows = []; out = {}
for version, data in (('submitted', frozen('02_human_protection_audit.csv')), ('corrected', revised('02_human_protection_audit_v1.1.0.csv'))):
    d = {r['event_id']: norm(r['exposure_before_local_impact']) for r in data}
    c = collections.Counter(d.values()); out[version] = d
    rows.append([version, c['YES'], c['LOCALITY_DEPENDENT'], c['NO'], c['UNRESOLVED'], ' '.join(e for e in EVENT_ORDER if d[e] == 'YES')])
write_csv(os.path.join(RESULTS, 's05_preimpact_counts.csv'), ['version', 'YES', 'LOCALITY_DEPENDENT', 'NO', 'UNRESOLVED', 'events_YES'], rows)
changed = [[e, out['submitted'][e], out['corrected'][e]] for e in EVENT_ORDER if out['submitted'][e] != out['corrected'][e]]
write_csv(os.path.join(RESULTS, 's05_preimpact_changed.csv'), ['event_id', 'submitted', 'corrected'], changed)
# classification columns of the corrected file against Supplementary Table 1 (panels A and B) of the Supplementary Information
WORD = {'observed': 'OBSERVED', 'unresolved': 'UNRESOLVED', 'yes': 'YES', 'no': 'NO', 'locality-dependent': 'LOCALITY_DEPENDENT'}
LAB = {r['event_label']: r['event_id'] for r in revised('display_labels_v1.1.0.csv')}
first = lambda t: WORD[re.match(r'[A-Za-z-]+', t.strip()).group(0).lower()]
cur = {r['event_id']: r for r in revised('02_human_protection_audit_v1.1.0.csv')}
mism = []
for tab, cols in (('SupplementaryTable1A_SI_v0.28.csv', (('Actual human action', 'actual_human_action'), ('Casualty-independent exposure evidence', 'casualty_independent_exposure_evidence'))),
                  ('SupplementaryTable1B_SI_v0.28.csv', (('Exposure before local impact', 'exposure_before_local_impact'),))):
    for r in read_csv(os.path.join(REFERENCE, tab)):
        e = LAB[r['Event']]
        for sc, dc in cols:
            a, b = first(r[sc]), norm(cur[e][dc]) if dc == 'exposure_before_local_impact' else cur[e][dc].split()[0]
            if a != b: mism.append([e, dc, b, r[sc][:80]])
write_csv(os.path.join(RESULTS, 's05_comparison_with_SupplementaryTable1.csv'), ['event_id', 'column', 'data_v1.1.0', 'supplementary_table_1'], mism)
print('classification cells differing from Supplementary Table 1:', len(mism)); [print('  ', m) for m in mism]
for r in rows: print(*r, sep='\t')
print('changed:', changed)
