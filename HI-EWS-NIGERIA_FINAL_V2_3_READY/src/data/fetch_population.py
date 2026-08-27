"""Download and normalize WorldPop Nigeria v3.0 administrative population."""
import io, re, sys, zipfile
from pathlib import Path
import pandas as pd
import geopandas as gpd
import requests
sys.path.append(str(Path(__file__).resolve().parents[2]))
from src.data.config import RAW, N_LGAS, WORLDPOP_ADMIN_URL
MASTER=RAW/'reference'/'nigeria_lga_master.csv'
OUT=RAW/'population'/'lga_population.csv'
CACHE=RAW/'population'/'NGA_population_v3_0_admin.zip'

def norm(x):
    return re.sub(r'[^a-z0-9]+','',str(x).lower())

def col(df,names):
    low={str(c).lower():c for c in df.columns}
    for n in names:
        if n.lower() in low: return low[n.lower()]
    for c in df.columns:
        n=str(c).lower().replace('_','').replace(' ','')
        if n in {x.lower().replace('_','').replace(' ','') for x in names}: return c
    return None

def read_admin_zip(path):
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        csvs=[n for n in names if n.lower().endswith('.csv')]
        if csvs:
            for n in csvs:
                try:
                    d=pd.read_csv(io.BytesIO(z.read(n)))
                    pc=col(d,['population','pop','lga_pop_total_scaled','total_population'])
                    nc=col(d,['lga_name','lganame','adm2nm','admin2Name_en','name'])
                    if pc and nc: return d
                except Exception: pass
        # WorldPop admin releases may be GIS files rather than CSVs.
        shp=[n for n in names if n.lower().endswith(('.shp','.gpkg','.geojson'))]
        if shp:
            tmp=path.parent/'_worldpop_admin_extract'; tmp.mkdir(exist_ok=True)
            z.extractall(tmp)
            for n in shp:
                fp=tmp/n
                try:
                    d=gpd.read_file(fp)
                    pc=col(d,['population','pop','lga_pop_total_scaled','total_population'])
                    nc=col(d,['lga_name','lganame','adm2nm','admin2Name_en','name'])
                    if pc and nc: return pd.DataFrame(d.drop(columns='geometry',errors='ignore'))
                except Exception: pass
    raise RuntimeError('WorldPop admin package was downloaded but no LGA population table could be identified.')

def main():
    if not MASTER.exists(): raise FileNotFoundError('Run build_lga_master.py first')
    m=pd.read_csv(MASTER)
    if len(m)!=N_LGAS or m.lga_pcode.nunique()!=N_LGAS: raise RuntimeError('Master is not 774 unique LGAs')
    if not CACHE.exists():
        CACHE.parent.mkdir(parents=True,exist_ok=True)
        print('Downloading WorldPop Nigeria v3.0 administrative population...')
        r=requests.get(WORLDPOP_ADMIN_URL,timeout=300); r.raise_for_status(); CACHE.write_bytes(r.content)
    p=read_admin_zip(CACHE)
    nc=col(p,['lga_name','lganame','adm2nm','admin2Name_en','name']); sc=col(p,['state_name','statename','adm1nm','admin1Name_en','state']); pc=col(p,['population','pop','lga_pop_total_scaled','total_population'])
    if not nc or not pc: raise RuntimeError(f'Cannot identify population/name columns in WorldPop data: {p.columns.tolist()}')
    p['_name']=p[nc].map(norm); m['_name']=m.lga_name.map(norm)
    if sc:
        p['_state']=p[sc].map(norm); m['_state']=m.state_name.fillna('').map(norm)
        x=m.merge(p[['_name','_state',pc]].drop_duplicates(['_name','_state']),on=['_name','_state'],how='left')
        if x[pc].isna().any():
            fallback=p[['_name',pc]].drop_duplicates('_name'); x=x.drop(columns=[pc]).merge(fallback,on='_name',how='left')
    else:
        x=m.merge(p[['_name',pc]].drop_duplicates('_name'),on='_name',how='left')
    x=x.rename(columns={pc:'population'}); x['population']=pd.to_numeric(x.population,errors='coerce')
    if x.population.isna().any():
        miss=x.loc[x.population.isna(),['lga_pcode','lga_name','state_name']]
        raise RuntimeError(f'WorldPop crosswalk failed for {len(miss)} LGAs:\n{miss.to_string(index=False)}')
    out=x[['lga_pcode','lga_name','state_name','population']].copy()
    out.to_csv(MASTER,index=False); OUT.parent.mkdir(parents=True,exist_ok=True); out.to_csv(OUT,index=False)
    print(f'POPULATION OK: {len(out)} LGAs; total={out.population.sum():,.0f}')
if __name__=='__main__': main()
