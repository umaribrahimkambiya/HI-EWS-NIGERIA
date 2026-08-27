class DataValidationError(RuntimeError):
    pass

def require_nonempty(df, label):
    if df is None or df.empty: raise DataValidationError(f'{label}: empty dataset')

def require_columns(df, cols, label):
    missing=[c for c in cols if c not in df.columns]
    if missing: raise DataValidationError(f'{label}: missing columns {missing}')

def require_unique(df, cols, label):
    if df.duplicated(cols).any(): raise DataValidationError(f'{label}: duplicate keys {cols}')
