"""Trading-date-aware trend calculations."""
from dataclasses import dataclass, asdict
import numpy as np
import pandas as pd
from raw_material_assistant.models import InsufficientDataError
@dataclass
class TrendResult:
    metrics: dict
    def to_dict(self): return asdict(self)['metrics']
def _prior(series: pd.Series, dates: pd.Series, target: pd.Timestamp):
    eligible=series[dates<=target]; return None if eligible.empty else float(eligible.iloc[-1])
def analyze_trend(df: pd.DataFrame, thresholds: dict, lookback_days: int=365) -> TrendResult:
    data=df.sort_values('trade_date').dropna(subset=['close']).copy()
    if len(data)<2: raise InsufficientDataError('At least two valid observations are required.')
    d=pd.to_datetime(data.trade_date); c=data.close.astype(float); latest=float(c.iloc[-1]); end=d.iloc[-1]
    metrics={'latest':latest,'observation_start':d.iloc[0].date().isoformat(),'observation_end':end.date().isoformat(),'observations':len(data)}
    for n in (5,20,60,120,250): metrics[f'ma_{n}']=float(c.rolling(n).mean().iloc[-1]) if len(c)>=n else None
    for label,months in [('1m',1),('3m',3),('6m',6),('12m',12)]:
        prev=_prior(c,d,end-pd.DateOffset(months=months)); metrics[f'change_{label}']=None if prev in (None,0) else latest/prev-1
    year_start=pd.Timestamp(year=end.year,month=1,day=1); prev=_prior(c,d,year_start); metrics['change_ytd']=None if prev in (None,0) else latest/prev-1
    cutoff=end-pd.Timedelta(days=lookback_days); recent=c[d>=cutoff]; hi=float(recent.max()); lo=float(recent.min())
    metrics.update({'recent_high':hi,'recent_low':lo,'distance_from_high':latest/hi-1,'distance_from_low':latest/lo-1})
    returns=c.pct_change()
    for n in (20,60): metrics[f'volatility_{n}']=float(returns.tail(n).std()*np.sqrt(252)) if len(returns.dropna())>=n else None
    primary=metrics['change_3m'] if metrics['change_3m'] is not None else metrics['change_1m']
    if primary is None: direction='insufficient_data'
    elif primary<=thresholds['strong_decrease']: direction='strong_decrease'
    elif primary<=thresholds['moderate_decrease']: direction='moderate_decrease'
    elif primary<thresholds['moderate_increase']: direction='stable'
    elif primary<thresholds['strong_increase']: direction='moderate_increase'
    else: direction='strong_increase'
    metrics['trend_direction']=direction; metrics['trend_strength']=abs(primary) if primary is not None else None
    expected=max(1,len(pd.bdate_range(d.iloc[0],end))); metrics['data_completeness']=min(1.0,len(data)/expected)
    return TrendResult(metrics)
