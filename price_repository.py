"""CLI entry point."""
import argparse, json
from datetime import date, timedelta
from pathlib import Path
import pandas as pd
from .config import get_settings, load_yaml
from .data_sources.akshare_source import AKSharePriceDataSource
from .models import AssistantError
from .reports.excel_report import export_excel
from .services.trend_service import analyze_trend

def parser():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('check-config'); sub.add_parser('discover-instruments')
    f=sub.add_parser('fetch-prices'); f.add_argument('--instrument',required=True); f.add_argument('--days',type=int,default=400)
    a=sub.add_parser('analyze'); a.add_argument('--material',required=True); a.add_argument('--csv')
    s=sub.add_parser('supplier-analysis'); s.add_argument('--supplier',required=True)
    e=sub.add_parser('generate-email'); e.add_argument('--supplier',required=True); e.add_argument('--language',choices=['de','en'],default='de')
    sub.add_parser('export-report'); return p

def main():
    args=parser().parse_args(); settings=get_settings()
    try:
        if args.command=='check-config':
            mats=load_yaml('config/materials.yaml'); print(json.dumps({'settings_ok':True,'materials':len(mats.get('materials',{})),'data_source':'akshare','demo_mode':settings.demo_mode},indent=2))
        elif args.command=='discover-instruments':
            src=AKSharePriceDataSource(); print(src.list_available_instruments().to_string(index=False))
        elif args.command=='fetch-prices':
            src=AKSharePriceDataSource(); df=src.fetch_daily_prices(args.instrument,date.today()-timedelta(days=args.days),date.today()); out=Path('data/raw')/f'{args.instrument}.csv'; out.parent.mkdir(parents=True,exist_ok=True); df.to_csv(out,index=False); print(out)
        elif args.command=='analyze':
            if not args.csv: raise AssistantError('Offline analysis requires --csv PATH. A verified material code may be fetched first.')
            df=pd.read_csv(args.csv); df['trade_date']=pd.to_datetime(df.trade_date); thresholds=load_yaml('config/settings.yaml')['trend_thresholds']; print(json.dumps(analyze_trend(df,thresholds).to_dict(),indent=2,default=str))
        elif args.command=='export-report': print(export_excel('data/exports/raw_material_report.xlsx',{}))
        else: raise AssistantError(f'{args.command} requires configured supplier data and validated market analysis; use the Streamlit workflow.')
    except AssistantError as exc: print(f'ERROR: {exc}'); raise SystemExit(2)
if __name__=='__main__': main()
