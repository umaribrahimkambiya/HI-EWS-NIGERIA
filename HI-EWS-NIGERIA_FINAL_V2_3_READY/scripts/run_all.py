"""Run the complete pipeline and stop at the first failed dependency."""
import subprocess,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
steps=[
('1/9 boundaries','src/data/fetch_boundaries.py'),('2/9 master','src/data/build_lga_master.py'),('3/9 population','src/data/fetch_population.py'),('4/9 rainfall','src/data/fetch_rainfall.py'),('5/9 flood impact','src/data/fetch_flood_impact.py'),('6/9 vulnerability','src/data/fetch_vulnerability.py'),('7/9 preflight','scripts/real_data_preflight.py'),('8/9 panel','src/preprocessing/build_panel.py'),('9/9 training','src/models/train.py')]
for label,rel in steps:
    print('\n'+'='*78); print(label); print('='*78,flush=True)
    try: subprocess.run([sys.executable,rel],cwd=ROOT,check=True)
    except subprocess.CalledProcessError as e:
        print(f'\nPIPELINE STOPPED at {label}. Exit code: {e.returncode}')
        print(f'Fix this stage and rerun: python {rel}')
        raise SystemExit(e.returncode)
print('\n'+'='*78+'\nPIPELINE COMPLETE: all stages passed.\n'+'='*78)
