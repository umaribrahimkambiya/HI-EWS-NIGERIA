$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Test-Path '.venv\Scripts\python.exe')) {
    py -3.13 -m venv .venv
}
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe scripts\doctor.py
& .\.venv\Scripts\python.exe scripts\run_all.py
Write-Host ''
Write-Host 'PIPELINE COMPLETE. Start dashboard with:'
Write-Host '.\.venv\Scripts\python.exe -m streamlit run dashboard\app.py'
