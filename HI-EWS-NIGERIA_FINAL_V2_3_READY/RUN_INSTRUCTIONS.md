# HI-EWS Nigeria V2.2 — clean run instructions

## Important correction
The package no longer requires the user's BNDA CSV just to start. If `data/raw/reference/BNDA_NGA_2000-01-01_lastupdate.csv` is present, its official ADM2 codes are preferred. If it is absent, the project uses the 774 geoBoundaries ADM2 geometries and creates a stable project administrative key from geoBoundaries `shapeID`. This key is explicitly **not claimed to be an official Nigerian P-code**.

## Install
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run everything
```powershell
python scripts\run_all.py
```

The pipeline runs boundaries → master → WorldPop population → CHIRPS rainfall → NEMA/OCHA flood observations → vulnerability proxy → preflight → panel → model.

## Dashboard
```powershell
streamlit run dashboard\app.py
```

## Optional reference file
If you have the BNDA file, place it here before running:
`data/raw/reference/BNDA_NGA_2000-01-01_lastupdate.csv`

The pipeline also downloads the WorldPop Nigeria v3.0 administrative population package automatically.
