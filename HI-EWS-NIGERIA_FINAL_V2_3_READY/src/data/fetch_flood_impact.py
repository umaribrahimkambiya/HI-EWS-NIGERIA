"""Download the NEMA/OCHA 2022 LGA flood-impact layer using ArcGIS JSON."""
import sys
from pathlib import Path
import pandas as pd
sys.path.append(str(Path(__file__).resolve().parents[2]))
from src.data.config import RAW, ARCGIS_FLOOD_QUERY, START_DATE, END_DATE
from src.utils.http import get_session
OUT=RAW/'impact'/'nigeria_flood_events.csv'
FIELDS='OBJECTID,LGA,State,Displaced_Persons,Persons_Affected,Number_of_floods,First_flood_date,Last_flood_date'

def main():
    s=get_session(); rows=[]; offset=0
    while True:
        params={'where':'1=1','outFields':FIELDS,'returnGeometry':'false','f':'json','resultRecordCount':2000,'resultOffset':offset}
        r=s.get(ARCGIS_FLOOD_QUERY,params=params,timeout=120); r.raise_for_status(); js=r.json()
        if 'error' in js: raise RuntimeError(f'ArcGIS query error: {js["error"]}')
        feats=js.get('features',[])
        if not feats: break
        rows.extend(f.get('attributes',{}) for f in feats)
        if len(feats)<2000: break
        offset += len(feats)
    if not rows: raise RuntimeError('ArcGIS returned zero flood records')
    out=[]
    for p in rows:
        start=pd.to_datetime(p.get('First_flood_date'),errors='coerce'); end=pd.to_datetime(p.get('Last_flood_date'),errors='coerce')
        if pd.isna(start): continue
        if pd.isna(end): end=start
        start=max(start,pd.Timestamp(START_DATE)); end=min(end,pd.Timestamp(END_DATE))
        if start>end: continue
        for d in pd.date_range(start.normalize(),end.normalize(),freq='D'):
            out.append({'lga_name_source':str(p.get('LGA') or '').strip(),'state_name':str(p.get('State') or '').strip(),'people_affected':pd.to_numeric(p.get('Persons_Affected'),errors='coerce'),'displaced':pd.to_numeric(p.get('Displaced_Persons'),errors='coerce'),'number_of_floods':pd.to_numeric(p.get('Number_of_floods'),errors='coerce'),'date':d.date(),'source':'NEMA_OCHA_2022_ARCGIS'})
    df=pd.DataFrame(out)
    if df.empty: raise RuntimeError('No dated flood observations remained after filtering')
    OUT.parent.mkdir(parents=True,exist_ok=True); df.to_csv(OUT,index=False)
    print(f'FLOOD OBSERVATIONS OK: {len(df):,} daily rows')
if __name__=='__main__': main()
