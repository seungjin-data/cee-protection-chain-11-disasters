"""4. Table 2 (90 cells: 15 event-locality records x 6 operational states) reproduced from the cell-level attribution file,
tallied by symbol, and compared cell by cell with Table 2 of the manuscript.
The symbol of each cell is an attribution recorded by the author with its basis (column attribution_basis); the script
assembles and counts these attributions and does not derive them from the documents."""
from common import *

STATES = ['Authority', 'Request', 'Dispatch', 'Arrival', 'Deployment', 'Field action']
cells = revised('table2_cell_attribution_v1.1.0.csv')
grid = collections.OrderedDict()
for c in cells:
    grid.setdefault(c['event_and_locality'], {'rel': c['relation_to_local_impact']})[c['operational_state']] = c['symbol']
rows = [[k] + [v[s] for s in STATES] + [v['rel']] for k, v in grid.items()]
hdr = ['Event and locality'] + STATES + ['Relation to local impact']
write_csv(os.path.join(TABLES, 'Table2_reproduced.csv'), hdr, rows)
tally = collections.Counter(c['symbol'] for c in cells)
by_state = [[s] + [sum(1 for c in cells if c['operational_state'] == s and c['symbol'] == y) for y in ('●', '●†', '○')] for s in STATES]
write_csv(os.path.join(RESULTS, 's04_table2_tally.csv'), ['operational_state', 'documented (●)', 'related record, attribution not established (●†)', 'unresolved (○)'],
          by_state + [['all 90 cells', tally['●'], tally['●†'], tally['○']]])
ref = read_csv(os.path.join(REFERENCE, 'Table2_manuscript_v0.41.csv'))
mism = [(i, h, rows[i][j], ref[i][h]) for i in range(15) for j, h in enumerate(hdr) if rows[i][j] != ref[i][h]]
write_csv(os.path.join(RESULTS, 's04_table2_comparison.csv'), ['row', 'column', 'reproduced', 'manuscript'], mism)
# every locality row of the mobilisation matrix corresponds to one Table 2 row
mob = revised('01_mobilisation_matrix_v1.1.0.csv')
assert len(mob) == len(rows) == 15
print(f"Table 2: {len(cells)} cells; ● {tally['●']}, ●† {tally['●†']}, ○ {tally['○']}; cells differing from the manuscript: {len(mism)}")
for x in mism: print('  ', x)
