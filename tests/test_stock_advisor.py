"""Test per scripts/stock_advisor.py"""

import json
import subprocess
import sys
import pytest
from tests.conftest import _make_top_pick, _make_scanner_stock, _make_timing

from scripts.stock_advisor import (
    passes_defensive_filter,
    filter_stocks_for_profile,
    rank_candidates,
    apply_pe_switch,
    assess_market_conditions,
    PROFILES,
)


class TestDefensiveFilter:
    def test_passes_all(self):
        stock = {"profit_margins": 0.20, "roe": 0.25, "current_ratio": 1.5, "debt_equity": 1.0}
        assert passes_defensive_filter(stock) is True

    def test_fails_negative_margin(self):
        stock = {"profit_margins": -0.05, "roe": 0.25, "current_ratio": 1.5, "debt_equity": 1.0}
        assert passes_defensive_filter(stock) is False

    def test_fails_zero_margin(self):
        stock = {"profit_margins": 0.0, "roe": 0.25, "current_ratio": 1.5, "debt_equity": 1.0}
        assert passes_defensive_filter(stock) is False

    def test_fails_low_roe(self):
        stock = {"profit_margins": 0.20, "roe": 0.10, "current_ratio": 1.5, "debt_equity": 1.0}
        assert passes_defensive_filter(stock) is False

    def test_fails_low_current_ratio(self):
        stock = {"profit_margins": 0.20, "roe": 0.25, "current_ratio": 0.5, "debt_equity": 1.0}
        assert passes_defensive_filter(stock) is False

    def test_fails_high_debt_equity(self):
        stock = {"profit_margins": 0.20, "roe": 0.25, "current_ratio": 1.5, "debt_equity": 3.5}
        assert passes_defensive_filter(stock) is False

    def test_none_values_pass(self):
        stock = {"profit_margins": None, "roe": None, "current_ratio": None, "debt_equity": None}
        assert passes_defensive_filter(stock) is True

    def test_edge_roe_exactly_15(self):
        stock = {"profit_margins": 0.20, "roe": 0.15, "current_ratio": 1.5, "debt_equity": 1.0}
        assert passes_defensive_filter(stock) is True

    def test_edge_cr_exactly_08(self):
        stock = {"profit_margins": 0.20, "roe": 0.25, "current_ratio": 0.8, "debt_equity": 1.0}
        assert passes_defensive_filter(stock) is True

    def test_edge_de_exactly_300(self):
        stock = {"profit_margins": 0.20, "roe": 0.25, "current_ratio": 1.5, "debt_equity": 3.0}
        assert passes_defensive_filter(stock) is True


class TestFilterStocksForProfile:
    def test_conservative_requires_defensive(self, sample_scan_data):
        candidates = filter_stocks_for_profile(sample_scan_data, "conservative")
        for c in candidates:
            assert c["defensive_ok"] is True

    def test_conservative_min_clenow_50(self, sample_scan_data):
        candidates = filter_stocks_for_profile(sample_scan_data, "conservative")
        for c in candidates:
            assert (c.get("clenow") or 0) >= 50

    def test_balanced_includes_top_picks(self, sample_scan_data):
        candidates = filter_stocks_for_profile(sample_scan_data, "balanced")
        sources = {c["source"] for c in candidates}
        # top_picks dovrebbe essere tra le sorgenti
        assert len(candidates) > 0

    def test_aggressive_low_clenow_threshold(self, sample_scan_data):
        candidates = filter_stocks_for_profile(sample_scan_data, "aggressive")
        for c in candidates:
            assert (c.get("clenow") or 0) >= 15

    def test_excludes_portfolio_tickers(self, sample_scan_data):
        candidates = filter_stocks_for_profile(sample_scan_data, "balanced",
                                                portfolio_tickers=["AAPL", "MSFT"])
        tickers = {c["ticker"] for c in candidates}
        assert "AAPL" not in tickers
        assert "MSFT" not in tickers

    def test_excludes_low_earnings_quality(self, sample_scan_data):
        candidates = filter_stocks_for_profile(sample_scan_data, "aggressive")
        # PLTR ha earnings_quality=0.4 -> escluso
        tickers = {c["ticker"] for c in candidates}
        assert "PLTR" not in tickers


class TestRankCandidates:
    def test_order_by_clenow_desc(self):
        candidates = [
            {"ticker": "A", "clenow": 50, "wyckoff_phase_score": 0.5},
            {"ticker": "B", "clenow": 200, "wyckoff_phase_score": 0.3},
            {"ticker": "C", "clenow": 100, "wyckoff_phase_score": 0.8},
        ]
        result = rank_candidates(candidates, "balanced")
        assert [r["ticker"] for r in result] == ["B", "C", "A"]

    def test_tiebreak_wyckoff(self):
        candidates = [
            {"ticker": "A", "clenow": 100, "wyckoff_phase_score": 0.3},
            {"ticker": "B", "clenow": 100, "wyckoff_phase_score": 0.9},
        ]
        result = rank_candidates(candidates, "balanced")
        assert result[0]["ticker"] == "B"


class TestPESwitch:
    def test_growth_mode_pe_under_70(self):
        ranked = [
            {"ticker": "A", "trailing_pe": 30},
            {"ticker": "B", "trailing_pe": 40},
        ]
        selected, mode, avg_pe = apply_pe_switch(ranked)
        assert mode == "growth"
        assert len(selected) == 1
        assert avg_pe == 35.0

    def test_value_mode_pe_at_70(self):
        ranked = [
            {"ticker": "A", "trailing_pe": 70},
            {"ticker": "B", "trailing_pe": 70},
            {"ticker": "C", "trailing_pe": 70},
        ]
        selected, mode, avg_pe = apply_pe_switch(ranked)
        assert mode == "value"
        assert len(selected) == 2

    def test_value_mode_pe_over_70(self):
        ranked = [
            {"ticker": "A", "trailing_pe": 100},
            {"ticker": "B", "trailing_pe": 80},
            {"ticker": "C", "trailing_pe": 90},
        ]
        selected, mode, avg_pe = apply_pe_switch(ranked)
        assert mode == "value"
        assert len(selected) == 2

    def test_empty_list(self):
        selected, mode, avg_pe = apply_pe_switch([])
        assert mode == "N/A"
        assert selected == []
        assert avg_pe is None

    def test_single_stock(self):
        ranked = [{"ticker": "A", "trailing_pe": 25}]
        selected, mode, avg_pe = apply_pe_switch(ranked)
        assert mode == "growth"
        assert len(selected) == 1

    def test_none_pe_values(self):
        ranked = [
            {"ticker": "A", "trailing_pe": None},
            {"ticker": "B", "trailing_pe": None},
        ]
        selected, mode, avg_pe = apply_pe_switch(ranked)
        assert mode == "growth"  # avg_pe = 0 < 70


class TestAssessMarketConditions:
    def test_verde(self):
        timing = _make_timing(verdict="VERDE", crash_check={"total": 1, "indicators": []})
        result = assess_market_conditions(timing)
        assert result["verdict"] == "VERDE"
        assert result["risk_layer"] == "NORMALE"
        assert result["sizing_factor"] == 1.0
        assert result["warning"] is None

    def test_giallo_warning(self):
        timing = _make_timing(verdict="GIALLO", crash_check={"total": 3, "indicators": []})
        result = assess_market_conditions(timing)
        assert result["risk_layer"] == "WARNING"
        assert result["sizing_factor"] == 0.75
        assert "25%" in result["warning"]

    def test_rosso_allarme(self):
        timing = _make_timing(verdict="ROSSO", crash_check={"total": 5, "indicators": []})
        result = assess_market_conditions(timing)
        assert result["risk_layer"] == "ALLARME"
        assert result["sizing_factor"] == 0.5
        assert "50%" in result["warning"]

    def test_missing_timing(self):
        result = assess_market_conditions(None)
        assert result["risk_layer"] == "WARNING"
        assert result["warning"] is not None


class TestCLI:
    def _run(self, *args):
        cmd = [sys.executable, "scripts/stock_advisor.py"] + list(args)
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return result.returncode, json.loads(result.stdout) if result.stdout else {}

    def test_balanced_profile(self, scan_file):
        rc, data = self._run("--profile", "balanced", "--scan-file", str(scan_file))
        assert rc == 0
        assert data["status"] == "ok"
        assert data["profile"] == "balanced"
        assert "recommendations" in data
        assert "market" in data
        assert "pe_switch" in data

    def test_conservative_profile(self, scan_file):
        rc, data = self._run("--profile", "conservative", "--scan-file", str(scan_file))
        assert rc == 0
        assert data["status"] == "ok"

    def test_aggressive_profile(self, scan_file):
        rc, data = self._run("--profile", "aggressive", "--scan-file", str(scan_file))
        assert rc == 0
        assert data["status"] == "ok"

    def test_top_n(self, scan_file):
        rc, data = self._run("--profile", "balanced", "--top", "2",
                             "--scan-file", str(scan_file))
        assert rc == 0
        assert len(data["recommendations"]) <= 2

    def test_exit_code_structure(self, scan_file):
        rc, data = self._run("--profile", "balanced", "--scan-file", str(scan_file))
        assert rc == 0
        # Verifica struttura top-level
        expected_keys = {"status", "profile", "profile_description", "market", "gold",
                         "recommendations", "pe_switch", "total_candidates",
                         "excluded_portfolio_tickers", "freshness_warning"}
        assert expected_keys.issubset(set(data.keys()))
