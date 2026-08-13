"""Plotly charts with source metadata in titles/subtitles."""
import plotly.graph_objects as go
from plotly.subplots import make_subplots
def price_chart(df, source: str, instrument: str, currency: str, unit: str):
    fig=go.Figure(); fig.add_scatter(x=df.trade_date,y=df.close,name='Close')
    for n in (20,60):
        if len(df)>=n: fig.add_scatter(x=df.trade_date,y=df.close.rolling(n).mean(),name=f'MA {n}')
    fig.update_layout(title=f'{instrument} | {source} | {currency}/{unit} | {df.trade_date.min().date()} to {df.trade_date.max().date()} | updated {df.trade_date.max().date()}',xaxis_title='Trade date',yaxis_title=f'{currency}/{unit}')
    return fig
def change_bar(trend: dict):
    labels=['1M','3M','6M','12M']; values=[trend.get(f'change_{x}') for x in ('1m','3m','6m','12m')]
    return go.Figure(go.Bar(x=labels,y=values)).update_layout(title='Trading-date matched changes',yaxis_tickformat='.1%')
