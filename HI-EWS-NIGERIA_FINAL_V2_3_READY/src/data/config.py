from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'data' / 'raw'
PROCESSED = ROOT / 'data' / 'processed'
FINAL = ROOT / 'data' / 'final'
MODELS = ROOT / 'models'
REPORTS = ROOT / 'reports'

START_DATE = '2018-01-01'
END_DATE = '2025-12-31'
TARGET_COL = 'flood_impact_next_7d'
FORECAST_HORIZON_DAYS = 7
JOIN_KEY = 'lga_pcode'
RANDOM_SEED = 42
N_LGAS = 774

GEOBOUNDARIES_API = 'https://www.geoboundaries.org/api/current/gbOpen/NGA/ADM2/'
WORLDPOP_ADMIN_URL = 'https://data.worldpop.org/repo/wopr/NGA/population/v3.0/NGA_population_v3_0_admin.zip'
CHIRPS_BASE = 'https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/netcdf/p25'
ARCGIS_FLOOD_QUERY = 'https://services2.arcgis.com/DEoxb4q3EJppiDKC/ArcGIS/rest/services/Nigeria_Flood_MP/FeatureServer/1/query'
SPACE2STATS_FLOOD_CSV = 'https://datacatalogfiles.worldbank.org/ddh-published/0066820/DR0095355/adm2_flood_exposure_15cm_1in100.csv'

for d in (RAW, PROCESSED, FINAL, MODELS, REPORTS):
    d.mkdir(parents=True, exist_ok=True)
