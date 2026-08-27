import sys
from pathlib import Path
import json,joblib,pandas as pd,numpy as np
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score,average_precision_score,precision_recall_fscore_support
sys.path.append(str(Path(__file__).resolve().parents[2]))
from src.data.config import PROCESSED,MODELS,REPORTS,TARGET_COL,RANDOM_SEED
FEATURES=['rainfall_mm','rainfall_anomaly_pct','rainfall_3d','rainfall_7d','rainfall_14d','rainfall_30d','population','population_density_per_km2','vulnerability_index']
def main():
    df=pd.read_parquet(PROCESSED/'lga_date_panel.parquet').sort_values('date')
    features=[c for c in FEATURES if c in df.columns]
    if len(features)<4: raise RuntimeError(f'Insufficient model features: {features}')
    df[features]=df[features].apply(pd.to_numeric,errors='coerce').fillna(0)
    # Strict temporal split: 2018-2022 train, 2023-2024 validation, 2025 test.
    tr=df.date.dt.year<=2022; va=df.date.dt.year.isin([2023,2024]); te=df.date.dt.year==2025
    if not tr.any() or not te.any(): raise RuntimeError('Temporal split has no train/test rows')
    model=RandomForestClassifier(n_estimators=400,min_samples_leaf=3,class_weight='balanced_subsample',random_state=RANDOM_SEED,n_jobs=-1,max_features='sqrt')
    model.fit(df.loc[tr,features],df.loc[tr,TARGET_COL])
    results={}
    for name,mask in [('validation',va),('test',te)]:
        if mask.sum() and df.loc[mask,TARGET_COL].nunique()>1:
            p=model.predict_proba(df.loc[mask,features])[:,1]; y=df.loc[mask,TARGET_COL]
            results[name]={'roc_auc':float(roc_auc_score(y,p)),'average_precision':float(average_precision_score(y,p)),'rows':int(mask.sum()),'positives':int(y.sum())}
    MODELS.mkdir(parents=True,exist_ok=True); joblib.dump({'model':model,'features':features},MODELS/'flood_ews_rf.joblib'); (REPORTS/'metrics.json').write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2)); print('MODEL OK')
if __name__=='__main__': main()
