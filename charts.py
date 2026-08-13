"""AKShare futures connector with normalized, traceable output.

AKShare aggregates public upstream sources. Endpoint availability and schemas can
change, so this adapter validates every response and never invents instruments.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
import logging
from typing import Any, Callable

import pandas as pd
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from .base import BasePriceDataSource
from raw_material_assistant.models import (
    DataSourceError,
    DataValidationError,
    SourceMetadata,
)

LOGGER = logging.getLogger(__name__)

_COLUMN_ALIASES = {
    "日期": "trade_date", "date": "trade_date", "trade_date": "trade_date",
    "开盘价": "open", "开盘": "open", "open": "open",
    "最高价": "high", "最高": "high", "high": "high",
    "最低价": "low", "最低": "low", "low": "low",
    "收盘价": "close", "收盘": "close", "close": "close",
    "结算价": "settlement", "结算": "settlement", "settle": "settlement",
    "成交量": "volume", "volume": "volume", "vol": "volume",
    "持仓量": "open_interest", "持仓": "open_interest", "hold": "open_interest",
}


class AKSharePriceDataSource(BasePriceDataSource):
    """Fetch Chinese futures history and instrument rules through AKShare."""

    def __init__(self, ak_module: Any | None = None):
        if ak_module is None:
            try:
                import akshare as ak_module  # type: ignore[no-redef]
            except ImportError as exc:
                raise DataSourceError("AKShare is not installed. Run: pip install akshare") from exc
        self._ak = ak_module

    @retry(
        retry=retry_if_exception_type((ConnectionError, TimeoutError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(min=1, max=8),
        reraise=True,
    )
    def test_connection(self) -> bool:
        """Call the instrument-rule endpoint and require a non-empty response."""
        frame = self._call_rule_endpoint()
        if frame is None or frame.empty:
            raise DataSourceError("AKShare connected, but futures_rule returned no instruments.")
        return True

    def list_available_instruments(self) -> pd.DataFrame:
        """Return AKShare's current futures rule table without guessed mappings."""
        frame = self._call_rule_endpoint()
        if frame is None or frame.empty:
            raise DataSourceError("AKShare futures instrument discovery returned no data.")
        out = frame.copy()
        out.columns = [str(col).strip() for col in out.columns]
        out["source"] = "akshare:futures_rule"
        out["discovered_at"] = pd.Timestamp.now(tz="UTC")
        return out

    def _call_rule_endpoint(self) -> pd.DataFrame:
        endpoint = getattr(self._ak, "futures_rule", None)
        if endpoint is None:
            raise DataSourceError("Installed AKShare has no futures_rule interface; upgrade AKShare.")
        try:
            return endpoint(date=date.today().strftime("%Y%m%d"))
        except TypeError:
            return endpoint()
        except Exception as exc:
            raise DataSourceError(f"AKShare futures_rule request failed: {exc}") from exc

    @retry(
        retry=retry_if_exception_type((ConnectionError, TimeoutError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(min=1, max=8),
        reraise=True,
    )
    def fetch_daily_prices(self, instrument_code: str, start: date, end: date) -> pd.DataFrame:
        """Fetch a verified contract or continuous symbol and normalize its schema."""
        if not instrument_code.strip():
            raise DataValidationError("instrument_code must not be empty")
        if end < start:
            raise DataValidationError("end date must not precede start date")

        frame, endpoint_name = self._fetch_history(instrument_code.strip(), start, end)
        if frame is None or frame.empty:
            raise DataSourceError(
                f"AKShare returned no data for {instrument_code}. Run discover-instruments, "
                "verify the contract/continuous symbol, and check the upstream source."
            )
        return self._standardize(frame, instrument_code.strip(), start, end, endpoint_name)

    def _fetch_history(self, code: str, start: date, end: date) -> tuple[pd.DataFrame, str]:
        """Prefer dated main-contract history, then contract daily history."""
        candidates: list[tuple[str, Callable[[], pd.DataFrame]]] = []
        main = getattr(self._ak, "futures_main_sina", None)
        if main is not None:
            candidates.append(("futures_main_sina", lambda: main(
                symbol=code,
                start_date=start.strftime("%Y%m%d"),
                end_date=end.strftime("%Y%m%d"),
            )))
        daily = getattr(self._ak, "futures_zh_daily_sina", None)
        if daily is not None:
            candidates.append(("futures_zh_daily_sina", lambda: daily(symbol=code)))
        if not candidates:
            raise DataSourceError(
                "Installed AKShare exposes neither futures_main_sina nor futures_zh_daily_sina."
            )

        errors: list[str] = []
        for name, call in candidates:
            try:
                frame = call()
                if frame is not None and not frame.empty:
                    return frame, name
                errors.append(f"{name}: empty response")
            except Exception as exc:
                errors.append(f"{name}: {exc}")
                LOGGER.warning("AKShare endpoint failed endpoint=%s error=%s", name, type(exc).__name__)
        raise DataSourceError(f"All AKShare history endpoints failed for {code}: {'; '.join(errors)}")

    def _standardize(
        self, frame: pd.DataFrame, code: str, start: date, end: date, endpoint_name: str
    ) -> pd.DataFrame:
        out = frame.rename(columns={col: _COLUMN_ALIASES.get(str(col).strip(), str(col).strip()) for col in frame.columns}).copy()
        required = {"trade_date", "close"}
        missing = required - set(out.columns)
        if missing:
            raise DataValidationError(
                f"AKShare {endpoint_name} response is missing fields: {sorted(missing)}; "
                f"received: {list(out.columns)}"
            )
        out["trade_date"] = pd.to_datetime(out["trade_date"], errors="coerce")
        if out["trade_date"].isna().any():
            raise DataValidationError(f"AKShare {endpoint_name} returned invalid dates.")
        mask = (out["trade_date"].dt.date >= start) & (out["trade_date"].dt.date <= end)
        out = out.loc[mask].copy()
        if out.empty:
            raise DataSourceError(f"AKShare has no {code} records inside {start} to {end}.")
        for col in ("open", "high", "low", "close", "settlement", "volume", "open_interest"):
            if col in out.columns:
                out[col] = pd.to_numeric(out[col], errors="coerce")
        if out["close"].isna().all() or (out["close"].dropna() <= 0).any():
            raise DataValidationError(f"AKShare {endpoint_name} returned invalid close prices.")
        out["source"] = f"akshare:{endpoint_name}"
        out["instrument_code"] = code
        out["fetched_at"] = datetime.now(timezone.utc)
        out["is_continuous_contract"] = endpoint_name == "futures_main_sina"
        out["data_quality_flag"] = "unvalidated"
        return out.sort_values("trade_date").drop_duplicates(
            ["instrument_code", "trade_date"], keep="last"
        ).reset_index(drop=True)

    def get_source_metadata(self) -> SourceMetadata:
        version = getattr(self._ak, "__version__", "unknown")
        return SourceMetadata(
            source="akshare",
            description=f"AKShare {version}; futures data from documented upstream public sources",
            endpoint="futures_rule/futures_main_sina/futures_zh_daily_sina",
            is_demo=False,
        )
