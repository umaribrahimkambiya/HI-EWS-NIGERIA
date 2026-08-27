from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_required_files():
    for p in ['src/data/config.py','src/data/fetch_boundaries.py','src/data/build_lga_master.py','src/data/fetch_population.py','src/data/fetch_rainfall.py','src/data/fetch_flood_impact.py','src/data/fetch_vulnerability.py','src/preprocessing/build_panel.py','src/models/train.py','scripts/run_all.py']:
        assert (ROOT/p).exists(), p
