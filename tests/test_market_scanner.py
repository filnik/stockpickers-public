"""Test per scripts/market_scanner.py"""

import json
import subprocess
import sys
import pytest
from tests.conftest import _make_scanner_stock

from scripts.market_scanner import (
    get_scanner_stocks,
    build_scanner_summary,
    annotate_portfolio,
)


class TestGetScannerStocks:
    def test_single_scanner(self, sample_scan_data):
        result = get_scanner_stocks(sample_scan_data, "quality")
        assert len(result) == 2
        assert result[0]["ticker"] == "MSFT"
        assert result[0]["source"] == "quality"

    def test_all_with_dedup(self, sample_scan_data):
        result = get_scanner_stocks(sample_scan_data, "all")
        tickers = [s["ticker"] for s in result]
        # No duplicati
        assert len(tickers) == len(set(tickers))
        # Tutti i ticker presenti
        expected = {"AAPL", "GOOGL", "AMZN", "MSFT", "V", "PLTR", "PYPL", "CRM"}
        assert set(tickers) == expected

    def test_empty_scanner(self, sample_scan_data):
        sample_scan_data["quality"] = []
        result = get_scanner_stocks(sample_scan_data, "quality")
        assert result == []

    def test_missing_scanner_key(self):
        result = get_scanner_stocks({}, "dips")
        assert result == []


class TestBuildScannerSummary:
    def test_counts(self, sample_scan_data):
        summary = build_scanner_summary(sample_scan_data)
        assert summary["top_picks"] == 2
        assert summary["quality"] == 2
        assert summary["dips"] == 1
        assert summary["growth"] == 1
        assert summary["fallen"] == 1
        assert summary["retracement"] == 1


class TestAnnotatePortfolio:
    def test_marks_owned(self):
        stocks = [{"ticker": "AAPL"}, {"ticker": "MSFT"}, {"ticker": "GOOGL"}]
        result = annotate_portfolio(stocks, ["AAPL", "GOOGL"])
        assert result[0]["in_portfolio"] is True
        assert result[1]["in_portfolio"] is False
        assert result[2]["in_portfolio"] is True

    def test_empty_portfolio(self):
        stocks = [{"ticker": "AAPL"}]
        result = annotate_portfolio(stocks, [])
        assert result[0]["in_portfolio"] is False


class TestCLI:
    def _run(self, *args):
        cmd = [sys.executable, "scripts/market_scanner.py"] + list(args)
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return result.returncode, json.loads(result.stdout) if result.stdout else {}

    def test_quality_scanner(self, scan_file):
        rc, data = self._run("--scanner", "quality", "--scan-file", str(scan_file))
        assert rc == 0
        assert data["status"] == "ok"
        assert data["scanner"] == "quality"
        assert "results" in data
        assert "summary" in data

    def test_all_scanner(self, scan_file):
        rc, data = self._run("--scanner", "all", "--scan-file", str(scan_file))
        assert rc == 0
        assert data["results_count"] > 0

    def test_sector_filter(self, scan_file):
        rc, data = self._run("--scanner", "all", "--sector", "Technology",
                             "--scan-file", str(scan_file))
        assert rc == 0
        assert data["filters"]["sector"] == "Technology"
        for r in data["results"]:
            assert "technology" in r.get("sector", "").lower()

    def test_clenow_filter(self, scan_file):
        rc, data = self._run("--scanner", "all", "--min-clenow", "100",
                             "--scan-file", str(scan_file))
        assert rc == 0
        for r in data["results"]:
            assert r.get("clenow", 0) >= 100

    def test_defensive_only(self, scan_file):
        rc, data = self._run("--scanner", "all", "--defensive-only",
                             "--scan-file", str(scan_file))
        assert rc == 0
        for r in data["results"]:
            assert r.get("defensive_ok") is True

    def test_sort_by_rating(self, scan_file):
        rc, data = self._run("--scanner", "all", "--sort", "rating",
                             "--scan-file", str(scan_file))
        assert rc == 0
        assert data["status"] == "ok"
