"""Build the canonical 774-LGA administrative master.

BNDA is optional. If supplied, its official adm2 codes/names are preferred.
Otherwise geoBoundaries provides the 774 geometries and stable shapeID-based
project keys. Population is joined in the population stage.
"""
import sys,re
from pathlib import Path
import pandas as pd
import geopandas as gpd
sys.path.append(str(Path(__file__).resolve().parents[2]))
from src.data.config import RAW,N_LGAS
BOUND=RAW/'boundaries'/'nigeria_lga.geojson'
BNDA=RAW/'reference'/'BNDA_NGA_2000-01-01_lastupdate.csv'
OUT=RAW/'reference'/'nigeria_lga_master.csv'

def norm(x): return re.sub(r'[^a-z0-9]+','',str(x).lower())
def find_col(df,names):
    for n in names:
        if n in df.columns:return n
        for c in df.columns:
            if str(c).lower()==n.lower(): return c
    return None

def main():
    if not BOUND.exists(): raise FileNotFoundError(f'Missing boundaries: {BOUND}. Run fetch_boundaries.py first.')
    g=gpd.read_file(BOUND)
    if len(g)!=N_LGAS: raise RuntimeError(f'Boundary layer has {len(g)} LGAs, expected {N_LGAS}')
    if 'lga_pcode' not in g.columns: raise RuntimeError('Boundary lacks lga_pcode; run fetch_boundaries.py again')
    master=pd.DataFrame({'lga_pcode':g.lga_pcode.astype(str),'lga_name':g.lga_name.astype(str),'state_name':''})

    # Prefer BNDA official codes/names when the user has supplied it.
    if BNDA.exists():
        b=pd.read_csv(BNDA)
        bc=find_col(b,['adm2cd','ADM2_PCODE','admin2Pcode','admin2_code']); bn=find_col(b,['adm2nm','ADM2_EN','admin2Name_en','lga_name']); bs=find_col(b,['adm1nm','ADM1_EN','admin1Name_en','state_name'])
        if bc and bn:
            bb=b.rename(columns={bc:'official_pcode',bn:'official_name'})
            if bs: bb=bb.rename(columns={bs:'official_state'})
            bb['_name']=bb.official_name.map(norm); master['_name']=master.lga_name.map(norm)
            cols=['_name','official_pcode','official_name']+(['official_state'] if 'official_state' in bb else [])
            bb=bb[cols].drop_duplicates('_name')
            master=master.merge(bb,on='_name',how='left',validate='one_to_one')
            master['lga_pcode']=master.official_pcode.fillna(master.lga_pcode)
            master['lga_name']=master.official_name.fillna(master.lga_name)
            if 'official_state' in master: master['state_name']=master.official_state.fillna('')
            master=master.drop(columns=[c for c in ['_name','official_pcode','official_name','official_state'] if c in master])

    if master.lga_pcode.duplicated().any(): raise RuntimeError('Duplicate LGA keys in master')
    master.to_csv(OUT,index=False)
    print(f'MASTER OK: {len(master)} LGAs -> {OUT}')
    if BNDA.exists(): print('BNDA reference detected: official admin2 codes preferred where names matched.')
    else: print('BNDA reference not present: using geoBoundaries shapeID-derived project keys (documented, stable).')
if __name__=='__main__': main()
