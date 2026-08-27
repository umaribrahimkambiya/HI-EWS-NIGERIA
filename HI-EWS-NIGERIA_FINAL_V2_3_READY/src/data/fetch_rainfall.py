"""Download CHIRPS daily rainfall and spatially average it to the 774 LGAs."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, xarray as xr, geopandas as gpd
from rasterio.features import rasterize
from rasterio.transform import from_origin
sys.path.append(str(Path(__file__).resolve().parents[2]))
from src.data.config import RAW,START_DATE,END_DATE,CHIRPS_BASE
from src.utils.http import download
OUT=RAW/'rainfall'/'lga_rainfall.csv'; BOUND=RAW/'boundaries'/'nigeria_lga.geojson'; CACHE=RAW/'rainfall'/'chirps_cache'

def yearly(year,gdf):
    url=f'{CHIRPS_BASE}/chirps-v2.0.{year}.days_p25.nc'; path=CACHE/f'chirps-v2.0.{year}.days_p25.nc'; tmp=path.with_suffix('.download')
    if not path.exists():
        print(f'Downloading CHIRPS {year}...')
        if tmp.exists(): tmp.unlink()
        download(url,tmp,timeout=900); tmp.replace(path)
    try: ds=xr.open_dataset(path,decode_times=True)
    except Exception:
        path.unlink(missing_ok=True); raise RuntimeError(f'CHIRPS {year} cache is corrupt. Delete cache and retry.')
    var=next((v for v in ['precip','precipitation','rainfall'] if v in ds.data_vars),None)
    if not var: var=list(ds.data_vars)[0]
    latname='latitude' if 'latitude' in ds.coords else 'lat'; lonname='longitude' if 'longitude' in ds.coords else 'lon'
    lat=ds[latname].values; lon=ds[lonname].values
    latmask=(lat>=3.0)&(lat<=14.0); lonmask=(lon>=2.5)&(lon<=15.0)
    lats=lat[latmask]; lons=lon[lonmask]
    if len(lats)<2 or len(lons)<2: ds.close(); raise RuntimeError(f'CHIRPS {year}: Nigeria crop window is empty')
    sub=ds[var].sel({latname:lats,lonname:lons})
    arr=sub.values.astype('float32')
    # Normalize to [time, latitude, longitude].
    dims=list(sub.dims); tdim=dims.index('time'); ladim=dims.index(latname); lodim=dims.index(lonname)
    arr=np.moveaxis(arr,[tdim,ladim,lodim],[0,1,2])
    lat_res=float(np.median(np.abs(np.diff(lats)))); lon_res=float(np.median(np.abs(np.diff(lons))))
    west=float(lons.min())-lon_res/2; north=float(lats.max())+lat_res/2
    g=gdf.to_crs(4326)
    ids=rasterize([(geom,i+1) for i,geom in enumerate(g.geometry) if geom is not None],out_shape=(len(lats),len(lons)),transform=from_origin(west,north,lon_res,lat_res),fill=0,dtype='int32')
    if lats[0] < lats[-1]: arr=arr[:,::-1,:]; ids=ids[::-1,:]
    rows=[]; dates=pd.to_datetime(ds['time'].values)
    for k,d in enumerate(dates):
        a=arr[k]; valid=np.isfinite(a)&(a>-9000); lab=ids.ravel(); vals=a.ravel(); good=(lab>0)&valid.ravel()
        sums=np.bincount(lab[good],weights=vals[good],minlength=len(g)+1); cnt=np.bincount(lab[good],minlength=len(g)+1)
        means=np.divide(sums,cnt,out=np.full(len(g)+1,np.nan),where=cnt>0)
        rows.extend((g.lga_pcode.iloc[i],d,float(means[i+1])) for i in range(len(g)))
    ds.close(); return pd.DataFrame(rows,columns=['lga_pcode','date','rainfall_mm'])

def main():
    if not BOUND.exists(): raise FileNotFoundError('Run fetch_boundaries.py first')
    g=gpd.read_file(BOUND)
    if len(g)!=774 or 'lga_pcode' not in g.columns: raise RuntimeError('Boundary file must contain exactly 774 LGAs and lga_pcode')
    frames=[yearly(y,g) for y in range(pd.Timestamp(START_DATE).year,pd.Timestamp(END_DATE).year+1)]
    df=pd.concat(frames,ignore_index=True); df['date']=pd.to_datetime(df.date)
    df=df[(df.date>=START_DATE)&(df.date<=END_DATE)]
    if df[['lga_pcode','date']].duplicated().any(): raise RuntimeError('Rainfall contains duplicate LGA-date keys')
    if df.lga_pcode.nunique()!=774: raise RuntimeError(f'Rainfall covers {df.lga_pcode.nunique()} LGAs, expected 774')
    counts=df.groupby('lga_pcode').size(); expected=(pd.Timestamp(END_DATE)-pd.Timestamp(START_DATE)).days+1
    if counts.min()!=expected or counts.max()!=expected: raise RuntimeError(f'Rainfall daily coverage is incomplete: expected {expected} days per LGA; got {counts.min()}-{counts.max()}')
    df['rainfall_long_term_avg_mm']=df.groupby('lga_pcode').rainfall_mm.transform('mean')
    df['rainfall_anomaly_pct']=(df.rainfall_mm-df.rainfall_long_term_avg_mm)/df.rainfall_long_term_avg_mm.replace(0,np.nan)*100
    OUT.parent.mkdir(parents=True,exist_ok=True); df.to_csv(OUT,index=False)
    print(f'RAINFALL OK: {len(df):,} rows; {df.date.min().date()} to {df.date.max().date()}')
if __name__=='__main__': main()
