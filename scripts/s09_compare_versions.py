"""11. Cell-by-cell comparison of the deposited version 1.0.0 with version 1.1.0 for the five analytical files.
Rows are matched by key (event_id and locality, event_id, row position for the Ahr matrix, row position for the registry);
for the registry, rows added in v1.1.0 are counted separately. Output: results/s09_changes_v1.0.0_to_v1.1.0.csv."""
from common import *

PAIRS = [('01_mobilisation_matrix.csv', os.path.join(REVISED, '01_mobilisation_matrix_v1.1.0.csv'), ('event_id', 'locality')),
         ('02_human_protection_audit.csv', os.path.join(REVISED, '02_human_protection_audit_v1.1.0.csv'), ('event_id',)),
         ('03_ahr_evidence_matrix.csv', os.path.join(REVISED, '03_ahr_evidence_matrix_v1.1.0.csv'), None),
         ('04_protection_chain_matrix.csv', os.path.join(REVISED, '04_protection_chain_matrix_v1.1.0.csv'), ('event_id',)),
         ('05_source_registry.csv', os.path.join(REGISTRY, '05_source_registry_v1.1.0.csv'), None)]
out = []; summ = []
for f0, f1, key in PAIRS:
    a, b = frozen(f0), read_csv(f1)
    assert list(a[0].keys()) == list(b[0].keys()), f0
    cols = list(a[0].keys())
    if key:
        ka = {tuple(r[k] for k in key): r for r in a}; kb = {tuple(r[k] for k in key): r for r in b}
        assert set(ka) == set(kb), f0
        pairs = [(' | '.join(k), ka[k], kb[k]) for k in ka]
    elif f0.startswith('05'):
        ta = collections.Counter(tuple(r[c] for c in cols) for r in a); tb = collections.Counter(tuple(r[c] for c in cols) for r in b)
        same = sum((ta & tb).values()); only_a = ta - tb; only_b = tb - ta
        for t in only_a.elements(): out.append([f0, 'row of v1.0.0 not present unchanged in v1.1.0', '', ' | '.join(t), ''])
        for t in only_b.elements(): out.append([f0, 'row of v1.1.0 not present unchanged in v1.0.0', '', '', ' | '.join(t)])
        summ.append([f0, len(a), len(b), len(b) - len(a), f'{same} rows identical', f'{sum(only_a.values())} v1.0.0 rows changed or removed; {sum(only_b.values())} v1.1.0 rows changed or new', ''])
        continue
    else:
        # rows are matched by position (the 82 rows keep their order and sub-unit); a renamed variable is reported as a change
        assert len(a) == len(b) and all((a[i]['event_id'], a[i]['sub_unit']) == (b[i]['event_id'], b[i]['sub_unit']) for i in range(len(a))), 'row order differs'
        pairs = [(f"row {i + 1}: {a[i]['sub_unit']} / {a[i]['variable']}", a[i], b[i]) for i in range(len(a))]
    n = 0; cells = collections.Counter()
    for k, ra, rb in pairs:
        for c in cols:
            if ra[c] != rb[c]:
                out.append([f0, k, c, ra[c], rb[c]]); n += 1; cells[c] += 1
    added = max(0, len(b) - len(a))
    summ.append([f0, len(a), len(b), added, n, len({x[1] for x in out if x[0] == f0}), '; '.join(f'{c} {v}' for c, v in cells.most_common())])
write_csv(os.path.join(RESULTS, 's09_changes_v1.0.0_to_v1.1.0.csv'), ['file', 'row_key', 'column', 'value_v1.0.0', 'value_v1.1.0'], out)
write_csv(os.path.join(RESULTS, 's09_changes_summary.csv'), ['file', 'rows_v1.0.0', 'rows_v1.1.0', 'rows_added', 'cells_changed_in_matched_rows', 'rows_with_a_change', 'changed_columns'], summ)
# Ahr evidence matrix: value counts of evidence_status and execution_state in the two versions
ahr = []
for col in ('evidence_status', 'execution_state'):
    c0 = collections.Counter(r[col] for r in frozen('03_ahr_evidence_matrix.csv')); c1 = collections.Counter(r[col] for r in revised('03_ahr_evidence_matrix_v1.1.0.csv'))
    for v in sorted(set(c0) | set(c1)): ahr.append([col, v, c0[v], c1[v]])
write_csv(os.path.join(RESULTS, 's09_ahr_value_counts.csv'), ['column', 'value', 'v1.0.0', 'v1.1.0'], ahr)
for s in summ: print(*s[:6], sep='\t')
for r in ahr: print('  Ahr', *r)
