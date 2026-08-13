"""Orchestrates source fetching and validation."""
from datetime import date
from .normalization_service import normalize_prices
class PriceService:
    def __init__(self, source): self.source=source
    def get(self, code: str, start: date, end: date): return normalize_prices(self.source.fetch_daily_prices(code,start,end))
