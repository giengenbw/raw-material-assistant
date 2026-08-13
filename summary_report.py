"""CSV and Excel source for traceable user-provided prices."""
from datetime import date
from pathlib import Path
import pandas as pd
from .base import BasePriceDataSource
from raw_material_assistant.models import DataValidationError, SourceMetadata
class CSVPriceDataSource(BasePriceDataSource):
    def __init__(self, path: str | Path): self.path=Path(path)
    def test_connection(self) -> bool: return self.path.is_file()
    def _read(self) -> pd.DataFrame:
        if not self.path.exists(): raise DataValidationError(f"File not found: {self.path}")
        df=pd.read_excel(self.path, engine='openpyxl') if self.path.suffix.lower() in {'.xlsx','.xlsm'} else pd.read_csv(self.path)
        required={'instrument_code','trade_date','close'}
        missing=required-set(df.columns)
        if missing: raise DataValidationError(f"Missing columns: {sorted(missing)}")
        df['trade_date']=pd.to_datetime(df['trade_date'], errors='coerce')
        if df['trade_date'].isna().any(): raise DataValidationError('Invalid trade_date values')
        return df
    def list_available_instruments(self) -> pd.DataFrame:
        df=self._read(); return df[['instrument_code']].drop_duplicates().sort_values('instrument_code')
    def fetch_daily_prices(self, instrument_code: str, start: date, end: date) -> pd.DataFrame:
        df=self._read(); mask=(df.instrument_code==instrument_code)&(df.trade_date.dt.date>=start)&(df.trade_date.dt.date<=end)
        return df.loc[mask].copy()
    def get_source_metadata(self) -> SourceMetadata:
        return SourceMetadata(source='user_file', description=str(self.path.resolve()), is_demo=False)
