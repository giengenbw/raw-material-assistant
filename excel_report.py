"""Uniform price-source interface."""
from abc import ABC, abstractmethod
from datetime import date
import pandas as pd
from raw_material_assistant.models import SourceMetadata
class BasePriceDataSource(ABC):
    @abstractmethod
    def test_connection(self) -> bool: ...
    @abstractmethod
    def list_available_instruments(self) -> pd.DataFrame: ...
    @abstractmethod
    def fetch_daily_prices(self, instrument_code: str, start: date, end: date) -> pd.DataFrame: ...
    def fetch_latest_price(self, instrument_code: str) -> pd.Series:
        frame=self.fetch_daily_prices(instrument_code, date.today().replace(year=date.today().year-1), date.today())
        if frame.empty: raise ValueError(f"No data for {instrument_code}")
        return frame.sort_values('trade_date').iloc[-1]
    @abstractmethod
    def get_source_metadata(self) -> SourceMetadata: ...
