"""Sequential fallback without fabricating data."""
from datetime import date
import pandas as pd
from .base import BasePriceDataSource
from raw_material_assistant.models import DataSourceError, SourceMetadata
class FallbackPriceDataSource(BasePriceDataSource):
    def __init__(self, sources): self.sources=list(sources)
    def test_connection(self): return any(s.test_connection() for s in self.sources)
    def list_available_instruments(self):
        frames=[s.list_available_instruments() for s in self.sources]
        return pd.concat([f for f in frames if not f.empty],ignore_index=True) if any(not f.empty for f in frames) else pd.DataFrame()
    def fetch_daily_prices(self, instrument_code: str, start: date, end: date):
        errors=[]
        for source in self.sources:
            try:
                data=source.fetch_daily_prices(instrument_code,start,end)
                if not data.empty: return data
            except Exception as exc: errors.append(str(exc))
        raise DataSourceError('All configured sources failed: '+'; '.join(errors))
    def get_source_metadata(self): return SourceMetadata(source='fallback',description='Configured sequential fallback')
