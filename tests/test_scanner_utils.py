"""Test per core/scanner_utils.py"""

import pytest
from tests.conftest import _make_top_pick, _make_scanner_stock

from core.scanner_utils import (
    normalize_candidate,
    filter_by_sector,
    filter_by_clenow_min,
    filter_by_defensive,
    filter_by_wyckoff_accumulation,
    sort_stocks,
    RATING_ORDER,
)


class TestNormalizeCandidate:
    def test_from_top_picks(self):
        stock = _make_top_pick(ticker="AAPL", fundamentals={"pe": 28, "fwd_pe": 25,
                               "rev_growth": 0.08, "margins": 0.26, "roe": 1.5})
        result = normalize_candidate(stock, "top_picks")
        assert result["ticker"] == "AAPL"
        assert result["source"] == "top_picks"
        assert result["trailing_pe"] == 28
        assert result["forward_pe"] == 25
        assert result["revenue_growth"] == 0.08
        assert result["profit_margins"] == 0.26

    def test_from_quality_scanner(self):
        stock = _make_scanner_stock("quality", ticker="MSFT", trailing_pe=35, forward_pe=30)
        result = normalize_candidate(stock, "quality")
        assert result["ticker"] == "MSFT"
        assert result["source"] == "quality"
        assert result["trailing_pe"] == 35
        assert result["forward_pe"] == 30
        assert result["rating"] == "BUY"

    def test_from_dips_scanner(self):
        stock = _make_scanner_stock("dips", ticker="AMZN", drop_pct=-12.0)
        result = normalize_candidate(stock, "dips")
        assert result["ticker"] == "AMZN"
        assert result["source"] == "dips"
        assert result["drop_pct"] == -12.0

    def test_missing_fields_default_gracefully(self):
        stock = {"ticker": "TEST"}
        result = normalize_candidate(stock, "quality")
        assert result["ticker"] == "TEST"
        assert result["name"] == ""
        assert result["trailing_pe"] is None
        assert result["clenow"] is None

    def test_schema_identical_for_both_formats(self):
        tp = normalize_candidate(_make_top_pick(), "top_picks")
        sc = normalize_candidate(_make_scanner_stock("quality"), "quality")
        assert set(tp.keys()) == set(sc.keys())


class TestFilters:
    def _make_stocks(self):
        return [
            {"ticker": "A", "sector": "Technology", "clenow": 150, "defensive_ok": True,
             "wyckoff_phase": "Accumulation"},
            {"ticker": "B", "sector": "Healthcare", "clenow": 80, "defensive_ok": False,
             "wyckoff_phase": "Distribution"},
            {"ticker": "C", "sector": "Technology", "clenow": 30, "defensive_ok": True,
             "wyckoff_phase": "Accumulation Phase B"},
            {"ticker": "D", "sector": "Financial Services", "clenow": None, "defensive_ok": True,
             "wyckoff_phase": "Markup"},
        ]

    def test_filter_sector_partial_match(self):
        stocks = self._make_stocks()
        result = filter_by_sector(stocks, "tech")
        assert len(result) == 2
        assert all(s["ticker"] in ("A", "C") for s in result)

    def test_filter_sector_case_insensitive(self):
        stocks = self._make_stocks()
        result = filter_by_sector(stocks, "HEALTH")
        assert len(result) == 1
        assert result[0]["ticker"] == "B"

    def test_filter_clenow_min(self):
        stocks = self._make_stocks()
        result = filter_by_clenow_min(stocks, 100)
        assert len(result) == 1
        assert result[0]["ticker"] == "A"

    def test_filter_clenow_none_excluded(self):
        stocks = self._make_stocks()
        result = filter_by_clenow_min(stocks, 1)
        assert all(s["ticker"] != "D" for s in result)

    def test_filter_defensive(self):
        stocks = self._make_stocks()
        result = filter_by_defensive(stocks)
        assert len(result) == 3
        assert all(s["defensive_ok"] for s in result)

    def test_filter_wyckoff_accumulation(self):
        stocks = self._make_stocks()
        result = filter_by_wyckoff_accumulation(stocks)
        assert len(result) == 2
        assert all("accumulation" in s["wyckoff_phase"].lower() for s in result)


class TestSortStocks:
    def test_sort_by_clenow_desc(self):
        stocks = [{"clenow": 50}, {"clenow": 200}, {"clenow": 100}]
        result = sort_stocks(stocks, "clenow")
        assert [s["clenow"] for s in result] == [200, 100, 50]

    def test_sort_by_rating(self):
        stocks = [{"rating": "HOLD"}, {"rating": "STRONG BUY"}, {"rating": "BUY"}]
        result = sort_stocks(stocks, "rating")
        assert [s["rating"] for s in result] == ["STRONG BUY", "BUY", "HOLD"]

    def test_sort_none_values_last(self):
        stocks = [{"clenow": None}, {"clenow": 100}, {"clenow": 50}]
        result = sort_stocks(stocks, "clenow")
        assert result[0]["clenow"] == 100
        assert result[1]["clenow"] == 50
        assert result[2]["clenow"] is None

    def test_sort_by_drop_pct_asc(self):
        stocks = [{"drop_pct": -5}, {"drop_pct": -20}, {"drop_pct": -10}]
        result = sort_stocks(stocks, "drop_pct", reverse=False)
        assert [s["drop_pct"] for s in result] == [-20, -10, -5]
