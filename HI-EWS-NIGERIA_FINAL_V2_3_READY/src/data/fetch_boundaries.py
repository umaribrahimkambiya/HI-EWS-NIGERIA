"""Download the authoritative 774 Nigeria ADM2 geometries from geoBoundaries."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[2]))
from src.data.config import RAW, GEOBOUNDARIES_API, N_LGAS
from src.utils.http import get_session
OUT=RAW/'boundaries'/'nigeria_lga.geojson'

def main():
    s=get_session(); meta=s.get(GEOBOUNDARIES_API,timeout=60).json()
    url=meta.get('gjDownloadURL') or meta.get('simplifiedGeometryGeoJSON')
    if not url: raise RuntimeError('geoBoundaries metadata has no GeoJSON download URL')
    r=s.get(url,timeout=180); r.raise_for_status(); gj=r.json()
    feats=gj.get('features',[])
    if len(feats)!=N_LGAS: raise RuntimeError(f'Expected {N_LGAS} ADM2 features, got {len(feats)}')
    for f in feats:
        p=f.setdefault('properties',{})
        if not p.get('shapeName'): raise RuntimeError('Boundary feature missing shapeName')
        sid=str(p.get('shapeID','')).strip()
        if not sid: raise RuntimeError('Boundary feature missing shapeID')
        # Stable project key; not claimed to be an official Nigerian p-code.
        p['lga_pcode']='NGA_ADM2_'+sid
        p['lga_name']=str(p['shapeName']).strip()
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(gj))
    print(f'BOUNDARIES OK: {len(feats)} LGAs -> {OUT}')
if __name__=='__main__': main()
