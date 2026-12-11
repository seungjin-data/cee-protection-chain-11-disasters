"""Run every analysis step in order and write a log to results/run_log.txt.
Usage (from the repository root): python3 scripts/run_all.py
Exit status 0 only if every step succeeds, every integrity check passes and every reported value is reproduced."""
import subprocess, sys, os, platform, datetime, importlib.metadata as md

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
STEPS = ['s01_integrity.py', 's02_stage_counts.py', 's03_table1.py', 's04_table2.py', 's05_preimpact.py', 's06_discontinuities.py',
         's07_agreement.py', 's08_leave_one_out.py', 's09_compare_versions.py', 's10_figures.py', 's11_check_reported_values.py']
os.makedirs(os.path.join(ROOT, 'results'), exist_ok=True)
log = open(os.path.join(ROOT, 'results', 'run_log.txt'), 'w', encoding='utf-8')
def say(s): print(s); log.write(s + '\n')
vers = []
for p in ('matplotlib', 'pillow'):
    try: vers.append(f'{p} {md.version(p)}')
    except md.PackageNotFoundError: vers.append(f'{p} not installed')
say(f'run started {datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}; Python {platform.python_version()}; ' + '; '.join(vers))
status = 0
for s in STEPS:
    r = subprocess.run([sys.executable, os.path.join(HERE, s)], cwd=HERE, capture_output=True, text=True)
    say(f'===== {s} (exit {r.returncode})'); say(r.stdout.rstrip())
    if r.stderr.strip(): say('stderr: ' + r.stderr.strip()[-2000:])
    status = status or r.returncode
say('ALL STEPS COMPLETED; ALL CHECKS PASSED' if status == 0 else 'AT LEAST ONE STEP FAILED OR ONE CHECK DID NOT MATCH; see above')
log.close(); sys.exit(status)
