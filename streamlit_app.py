"""Date, currency, unit, duplicate and quality normalization."""
import numpy as np
import pandas as pd
from raw_material_assistant.models import DataValidationError
PRICE_COLUMNS=('open','high','low','close','settlement')
def normalize_prices(df: pd.DataFrame) -> pd.DataFrame:
    out=df.copy(); out['trade_date']=pd.to_datetime(out['trade_date'],utc=True).dt.tz_convert('UTC').dt.tz_localize(None)
    out=out.sort_values('trade_date').drop_duplicates(['instrument_code','trade_date'],keep='last')
    for col in PRICE_COLUMNS:
        if col in out: out[col]=pd.to_numeric(out[col],errors='coerce')
    if 'close' not in out or (out['close']<=0).any(): raise DataValidationError('Close prices must be present and positive.')
    out['data_quality_flag']=np.where(out['close'].isna(),'missing_price','ok')
    return out.reset_index(drop=True)
def convert_currency(df: pd.DataFrame, rate: float, target: str, rate_date, rate_source: str) -> pd.DataFrame:
    if rate<=0: raise DataValidationError('FX rate must be positive')
    out=df.copy(); out['original_price']=out['close']; out['original_currency']=out['currency']; out['fx_rate']=rate
    out['close']=out['close']*rate; out['currency']=target; out['fx_rate_date']=pd.Timestamp(rate_date); out['fx_source']=rate_source
    return out
def convert_unit(df: pd.DataFrame, factor: float, target: str) -> pd.DataFrame:
    if factor<=0: raise DataValidationError('Unit factor must be positive')
    out=df.copy(); out['original_unit']=out['unit']; out['unit_factor']=factor
    for c in PRICE_COLUMNS:
        if c in out: out[c]=out[c]*factor
    out['unit']=target; return out
