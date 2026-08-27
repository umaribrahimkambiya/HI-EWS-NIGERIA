import re, sys
from pathlib import Path
import pandas as pd, numpy as np
sys.path.append(str(Path(__file__).resolve().parents[2]))
from src.data.config import RAW,PROCESSED,TARGET_COL,FORECAST_HORIZON_DAYS,N_LGAS

def norm(x): return re.sub(r'[^a-z0-9]+','',str(x).lower().replace('&','and'))

def main():
    paths={k:RAW/sub for k,sub in {'master':'reference/nigeria_lga_master.csv','rain':'rainfall/lga_rainfall.csv','impact':'impact/nigeria_flood_events.csv','vuln':'vulnerability/lga_vulnerability.csv'}.items()}
    for k,p in paths.items():
        if not p.exists(): raise FileNotFoundError(f'Missing {k}: {p}. Run the corresponding data stage first.')
    master=pd.read_csv(paths['master']); rain=pd.read_csv(paths['rain']); impact=pd.read_csv(paths['impact']); vuln=pd.read_csv(paths['vuln'])
    if len(master)!=N_LGAS or master.lga_pcode.nunique()!=N_LGAS: raise RuntimeError('Master is not 774 unique LGAs')
    master['_name']=master.lga_name.map(norm); impact['_name']=impact.lga_name_source.map(norm)
    # First exact name+state, then name-only fallback for records whose source state is blank/different.
    master['_state']=master.state_name.fillna('').map(norm); impact['_state']=impact.state_name.fillna('').map(norm)
    exact_map=master.drop_duplicates(['_name','_state']).set_index(['_name','_state'])['lga_pcode'].to_dict()
    name_map=master.drop_duplicates('_name').set_index('_name')['lga_pcode'].to_dict()
    impact['lga_pcode']=[exact_map.get((n,st), name_map.get(n)) for n,st in zip(impact['_name'],impact['_state'])]
    if impact.lga_pcode.isna().any():
        missing=impact.loc[impact.lga_pcode.isna(),'lga_name_source'].drop_duplicates().head(40).tolist(); raise RuntimeError(f'Flood LGA names not resolved ({len(missing)} shown): {missing}')
    impact['date']=pd.to_datetime(impact.date,errors='coerce').dt.normalize(); rain['date']=pd.to_datetime(rain.date,errors='coerce').dt.normalize()
    if rain[['lga_pcode','date']].duplicated().any(): raise RuntimeError('Rainfall has duplicate LGA-date keys')
    events=impact[['lga_pcode','date']].dropna().drop_duplicates(); events['event']=1
    panel=rain.merge(master.drop(columns=['_name','_state']),on='lga_pcode',how='left',validate='many_to_one')
    panel=panel.merge(vuln,on='lga_pcode',how='left',validate='many_to_one')
    ev=events.set_index(['lga_pcode','date'])['event']
    panel['_event_today']=[ev.get((a,b),0) for a,b in zip(panel.lga_pcode,panel.date)]
    panel=panel.sort_values(['lga_pcode','date']).reset_index(drop=True)
    g=panel.groupby('lga_pcode',group_keys=False)
    for w in [3,7,14,30]: panel[f'rainfall_{w}d']=g.rainfall_mm.transform(lambda s:s.rolling(w,min_periods=w).sum())
    future=pd.Series(0,index=panel.index,dtype='int64')
    for i in range(1,FORECAST_HORIZON_DAYS+1): future=future+g['_event_today'].shift(-i,fill_value=0).astype(int)
    panel[TARGET_COL]=(future>0).astype(int); panel=panel.drop(columns=['_event_today'])
    panel=panel.replace([np.inf,-np.inf],np.nan)
    out=PROCESSED/'lga_date_panel.parquet'; out.parent.mkdir(parents=True,exist_ok=True); panel.to_parquet(out,index=False)
    print(f'PANEL OK: {len(panel):,} rows; LGAs={panel.lga_pcode.nunique()}; dates={panel.date.nunique()}; target_rate={panel[TARGET_COL].mean():.3%}')
if __name__=='__main__': main()
