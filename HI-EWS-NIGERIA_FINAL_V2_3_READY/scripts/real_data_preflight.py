import sys
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.data.config import RAW,N_LGAS,START_DATE,END_DATE
paths={'master':RAW/'reference/nigeria_lga_master.csv','population':RAW/'population/lga_population.csv','rainfall':RAW/'rainfall/lga_rainfall.csv','impact':RAW/'impact/nigeria_flood_events.csv','vulnerability':RAW/'vulnerability/lga_vulnerability.csv'}
for k,p in paths.items():
    if not p.exists(): raise SystemExit(f'PREFLIGHT FAIL: missing {k}: {p}')
m=pd.read_csv(paths['master']); pop=pd.read_csv(paths['population']); r=pd.read_csv(paths['rainfall']); i=pd.read_csv(paths['impact']); v=pd.read_csv(paths['vulnerability'])
if len(m)!=N_LGAS or m.lga_pcode.nunique()!=N_LGAS: raise SystemExit('PREFLIGHT FAIL: master is not 774 unique LGAs')
if pop.lga_pcode.nunique()!=N_LGAS or pop.population.isna().any(): raise SystemExit('PREFLIGHT FAIL: population does not cover 774 LGAs with valid values')
r.date=pd.to_datetime(r.date,errors='coerce')
if r.lga_pcode.nunique()!=N_LGAS: raise SystemExit(f'PREFLIGHT FAIL: rainfall covers {r.lga_pcode.nunique()} LGAs')
if r.date.isna().any() or r[['lga_pcode','date']].duplicated().any(): raise SystemExit('PREFLIGHT FAIL: rainfall has invalid/duplicate LGA-date keys')
expected=(pd.Timestamp(END_DATE)-pd.Timestamp(START_DATE)).days+1
counts=r.groupby('lga_pcode').size()
if counts.min()!=expected or counts.max()!=expected: raise SystemExit(f'PREFLIGHT FAIL: rainfall daily coverage incomplete: {counts.min()}-{counts.max()} days/LGA, expected {expected}')
if v.lga_pcode.nunique()!=N_LGAS or v.vulnerability_index.isna().any(): raise SystemExit('PREFLIGHT FAIL: vulnerability does not cover 774 LGAs with valid index')
if i.empty: raise SystemExit('PREFLIGHT FAIL: no flood observations')
print('REAL DATA PREFLIGHT: PASS')
print(f'  Master: {len(m)} LGAs')
print(f'  Population: {len(pop)} LGAs')
print(f'  Rainfall: {len(r):,} rows, {r.date.min().date()} -> {r.date.max().date()}')
print(f'  Flood observations: {len(i):,} daily rows')
print(f'  Vulnerability: {len(v)} LGAs')
print('  LABEL COVERAGE NOTE: NEMA/OCHA source is primarily 2022; this is not a complete 2018-2025 event archive.')
