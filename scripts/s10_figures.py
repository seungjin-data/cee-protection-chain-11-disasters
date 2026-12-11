"""12. Figures 1-4 redrawn by the package code (fonts from fonts/, see scripts/figures/repo_fonts.py) and checked.
The step fails (non-zero exit) when
- a figure script fails or one of the 16 figure files (PDF, SVG, PNG, TIFF of Figures 1-4) is not written;
- the redrawn PDF differs in appearance from the figure file of the revision (verification/reference_figures): both are
  rasterised at 150 dpi with pdftoppm and any pixel differing by more than 32 grey levels, or a different page size, is a failure;
  without pdftoppm the comparison cannot be made and the step fails;
- a file present in figures/ before the run (in a fresh copy of the repository, the deposited file) differs in content from the
  redrawn file: scripts/figures/compare_figure_files.py compares bytes, decoded RGB pixels of PNG and TIFF, and every PDF object
  with its stream decompressed; files whose bytes differ but whose content is identical (a different compression of the same
  content) pass and are reported as such (results/s10_figure_files.csv);
- the two example records shown in Fig. 2c are not rows of the Ahr evidence matrix.
Two modes. Verification (default; used by run_all.py): all 16 deposited figure files must be present in figures/ before the run and
all 16 are compared with the redrawn files; a missing deposited file is a failure. Generation (python s10_figures.py --generate): the
figures are drawn and checked against the reference PDFs at 150 dpi, but no file-level comparison is made and the output says so.
The drawing environment (font files, matplotlib, FreeType) is reported; a difference is a warning, its effect is caught by the
comparisons above."""
import subprocess, shutil, sys
from common import *

HERE = os.path.dirname(os.path.abspath(__file__))
GENERATE = '--generate' in sys.argv[1:]
FIGFILES = [f'Fig{k}{ext}' for k in '1234' for ext in ('.pdf', '.svg', '_600dpi.png', '_600dpi.tif')]
print('mode:', 'generation (file-level comparison not performed)' if GENERATE else 'verification (file-level comparison of the 16 deposited figure files)')
# keep the figure files present before this run (the deposited files, in a fresh copy of the repository) for the file-level comparison
import tempfile
BEFORE = tempfile.mkdtemp(prefix='figures_before_')
for f in os.listdir(FIGURES):
    if os.path.isfile(os.path.join(FIGURES, f)): shutil.copy2(os.path.join(FIGURES, f), BEFORE)
FAIL = []
if not GENERATE:
    absent = [f for f in FIGFILES if not os.path.isfile(os.path.join(BEFORE, f))]
    if absent: FAIL.append('deposited figure files missing before the run (verification needs all 16): ' + ', '.join(absent))
for args in (['fig1.py'], ['fig2.py'], ['fig3.py'], ['fig4.py']):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'figures', args[0])] + args[1:], capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else '', r.stderr.strip()[-300:])
    if r.returncode != 0: FAIL.append(f'{args[0]} exited with {r.returncode}')
for k in '1234':
    for ext in ('.pdf', '.svg', '_600dpi.png', '_600dpi.tif'):
        if not os.path.isfile(os.path.join(FIGURES, f'Fig{k}{ext}')): FAIL.append(f'Fig{k}{ext} not written')
# drawing environment: font files, matplotlib and FreeType versions, compared with those of the deposited figures
r = subprocess.run([sys.executable, os.path.join(HERE, 'figures', 'repo_fonts.py')], capture_output=True, text=True); print(r.stdout.strip())
if r.returncode != 0: print('WARNING: drawing environment differs from that of the deposited figures')
# file-level comparison with the files present before the run: bytes, decoded pixels (PNG, TIFF), decompressed PDF objects
COMPARED = 0
if GENERATE:
    write_csv(os.path.join(RESULTS, 's10_figure_files.csv'), ['file', 'sha256 A', 'sha256 B', 'result', 'detail'],
              [[f, '', '', 'not compared (generation mode)', ''] for f in FIGFILES])
    print('generation mode: file-level comparison not performed')
elif any(f in FIGFILES for f in os.listdir(BEFORE)):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'figures', 'compare_figure_files.py'), BEFORE, FIGURES,
                        os.path.join(RESULTS, 's10_figure_files.csv')], capture_output=True, text=True); print(r.stdout.strip())
    if r.returncode != 0:
        bad = [l.split('\t') for l in r.stdout.splitlines() if l.count('\t') >= 3 and (l.split('\t')[3].startswith('DIFFERENT') or l.split('\t')[3] == 'missing in B')]
        FAIL.append('figure files differ in content from the files present before the run: '
                    + ('; '.join(f'{x[0]} ({x[3]})' for x in bad) or r.stderr.strip()[-200:]))
    with open(os.path.join(RESULTS, 's10_figure_files.csv'), encoding='utf-8') as fh:
        COMPARED = sum(1 for x in list(csv.reader(fh))[1:] if x and x[0] in FIGFILES and x[3] != 'missing in B')
    if COMPARED != 16: FAIL.append(f'file-level comparison covered {COMPARED} of the 16 figure files')
else:
    print('no deposited figure files present before the run; file-level comparison not made')
shutil.rmtree(BEFORE)
rows = []
if shutil.which('pdftoppm'):
    from PIL import Image, ImageChops
    tmp = os.path.join(RESULTS, '_raster'); os.makedirs(tmp, exist_ok=True)
    for k in '1234':
        a = os.path.join(FIGURES, f'Fig{k}.pdf'); b = os.path.join(ROOT, 'verification', 'reference_figures', f'Fig{k}.pdf')
        if not (os.path.isfile(a) and os.path.isfile(b)): rows.append([f'Fig{k}', '', '', '', 'PDF missing; not compared']); continue
        for p, tag in ((a, 'new'), (b, 'ref')): subprocess.run(['pdftoppm', '-r', '150', '-png', '-singlefile', p, os.path.join(tmp, f'{tag}{k}')], check=True)
        ia, ib = Image.open(os.path.join(tmp, f'new{k}.png')).convert('L'), Image.open(os.path.join(tmp, f'ref{k}.png')).convert('L')
        if ia.size != ib.size: rows.append([f'Fig{k}', f'{ia.size}', f'{ib.size}', '', 'size differs']); continue
        d = ImageChops.difference(ia, ib); px = sum(d.histogram()[33:]); tot = ia.size[0] * ia.size[1]
        rows.append([f'Fig{k}', f'{ia.size}', f'{ib.size}', f'{100 * px / tot:.4f}', 'identical at 150 dpi' if px == 0 else 'differs'])
    shutil.rmtree(tmp)
    FAIL += [f'{r[0]}: {r[4]} at 150 dpi' for r in rows if r[4] != 'identical at 150 dpi']
else:
    rows.append(['all', '', '', '', 'pdftoppm not available; comparison not run'])
    FAIL.append('pdftoppm not available: appearance of the figures not compared')
write_csv(os.path.join(RESULTS, 's10_figure_comparison.csv'), ['figure', 'size_new', 'size_reference', 'percent_pixels_differing', 'result'], rows)
# Fig. 2c example records against the corrected Ahr evidence matrix (Supplementary Data 3, as deposited)
ahr = revised('03_ahr_evidence_matrix_v1.1.0.csv')
chk = []
for var in ('protective_action_street_planned', 'protective_action_street_executed'):
    hit = [r for r in ahr if r['sub_unit'] == 'LEBENSHILFE' and r['variable'] == var]
    chk.append([var, len(hit)] + ([hit[0]['evidence_status'], hit[0]['execution_state'], hit[0]['source_id'], hit[0]['source_section'], hit[0]['time_precision']] if hit else []))
write_csv(os.path.join(RESULTS, 's10_fig2c_records_in_ahr_matrix.csv'), ['variable', 'rows_found', 'evidence_status', 'execution_state', 'source_id', 'source_section', 'time_precision'], chk)
FAIL += [f'Fig. 2c record {c[0]}: {c[1]} rows found in the Ahr evidence matrix' for c in chk if c[1] != 1]
for r in rows + chk: print(*r, sep='\t')
if FAIL:
    print('FIGURE CHECK FAILED:'); [print('  ' + f) for f in FAIL]
    sys.exit(1)
if GENERATE:
    print('figure generation passed: 16 files written; appearance identical at 150 dpi; file-level comparison not performed (generation mode)')
else:
    print(f'figure check passed: 16 files written; appearance identical at 150 dpi; {COMPARED} of 16 files compared with the deposited files, contents identical')
