from pathlib import Path
import streamlit as st, pandas as pd, joblib
ROOT=Path(__file__).resolve().parents[1]
st.set_page_config(page_title='HI-EWS Nigeria',layout='wide')
st.title('HI-EWS Nigeria — Flood Early Warning System')
p=ROOT/'data/processed/lga_date_panel.parquet'; m=ROOT/'models/flood_ews_rf.joblib'
if not p.exists():
    st.error('The processed panel does not exist yet.')
    st.code('python scripts\\run_all.py')
    st.stop()
df=pd.read_parquet(p)
st.metric('LGAs',df.lga_pcode.nunique()); st.metric('Panel rows',f'{len(df):,}'); st.metric('7-day positive rate',f'{df.flood_impact_next_7d.mean():.2%}')
if df.flood_impact_next_7d.sum()==0:
    st.warning('No observed flood labels are present in the panel. The model cannot provide meaningful supervised risk scores until real flood observations are available.')
if m.exists():
    bundle=joblib.load(m); feats=bundle['features']; missing=[c for c in feats if c not in df.columns]
    if missing: st.error(f'Model feature columns missing from panel: {missing}')
    else:
        x=df[feats].apply(pd.to_numeric,errors='coerce').fillna(0)
        df['risk_score']=bundle['model'].predict_proba(x)[:,1]
        latest=df.date.max(); view=df[df.date==latest].sort_values('risk_score',ascending=False).head(20)
        st.subheader(f'Top LGA risk scores — {latest.date()}')
        st.dataframe(view[['lga_pcode','lga_name','state_name','risk_score']].reset_index(drop=True),use_container_width=True)
        st.caption('Risk scores are model probabilities, not observed flood probabilities. The current NEMA/OCHA label source is concentrated in 2022; see reports/metrics.json and README for the coverage limitation.')
else:
    st.info('Model has not been trained yet. Run scripts/run_all.py.')
