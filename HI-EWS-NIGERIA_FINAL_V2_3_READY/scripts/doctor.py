"""Local project diagnostic. Does not download large datasets."""
import sys, importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
print('HI-EWS Nigeria project doctor')
print('ROOT:',ROOT)
required=['src/data/fetch_boundaries.py','src/data/build_lga_master.py','src/data/fetch_population.py','src/data/fetch_rainfall.py','src/data/fetch_flood_impact.py','src/data/fetch_vulnerability.py','src/preprocessing/build_panel.py','src/models/train.py','dashboard/app.py','requirements.txt']
missing=[p for p in required if not (ROOT/p).exists()]
print('Source files:', 'OK' if not missing else 'MISSING '+str(missing))
for mod in ['pandas','numpy','requests','geopandas','rasterio','xarray','netCDF4','pyarrow','sklearn','joblib','streamlit']:
    try: importlib.import_module(mod); print(f'package {mod}: OK')
    except Exception as e: print(f'package {mod}: MISSING ({e})')
for p in ['data/raw/boundaries/nigeria_lga.geojson','data/raw/reference/nigeria_lga_master.csv','data/raw/population/lga_population.csv','data/raw/rainfall/lga_rainfall.csv','data/raw/impact/nigeria_flood_events.csv','data/raw/vulnerability/lga_vulnerability.csv','data/processed/lga_date_panel.parquet','models/flood_ews_rf.joblib']:
    print(f'{p}: {"PRESENT" if (ROOT/p).exists() else "not yet created"}')
print('\nNEXT: python scripts/run_all.py')
