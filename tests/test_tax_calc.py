"""Test per scripts/tax_calc.py — funzioni pure + integration CLI."""

import json
import subprocess
import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.tax_calc import calculate_tax, calculate_portfolio_tax
from core.portfolio_manager import PortfolioManager

SCRIPT = str(Path(__file__).resolve().parent.parent / "scripts" / "tax_calc.py")


class TestCalculateTax:
    def test_positive_gain(self):
        r = calculate_tax(1000, 0.26)
        assert r["gross_gain"] == 1000
        assert r["tax_amount"] == 260
        assert r["net_gain"] == 740

    def test_negative_gain(self):
        r = calculate_tax(-500, 0.26)
        assert r["tax_amount"] == 0
        assert r["net_gain"] == -500

    def test_zero_gain(self):
        r = calculate_tax(0, 0.26)
        assert r["tax_amount"] == 0
        assert r["net_gain"] == 0

    def test_custom_rate(self):
        r = calculate_tax(1000, 0.19)
        assert r["tax_rate"] == 0.19
        assert r["tax_amount"] == 190

    def test_rounding(self):
        r = calculate_tax(333.33, 0.26)
        assert r["tax_amount"] == 86.67
        assert r["net_gain"] == 246.66


class TestCalculatePortfolioTax:
    def test_portfolio_with_gain(self):
        mgr = PortfolioManager(state_file=None)
        mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA"})
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")
        prices = {"NVDA": 150.0}
        r = calculate_portfolio_tax(mgr, prices, 0.26)
        assert len(r["positions"]) == 1
        pos = r["positions"][0]
        assert pos["ticker"] == "NVDA"
        assert pos["unrealized_gain"] == 250.0
        assert pos["tax_if_sold"] == 65.0
        assert r["totals"]["unrealized_gain"] == 250.0

    def test_portfolio_with_loss(self):
        mgr = PortfolioManager(state_file=None)
        mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA"})
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")
        prices = {"NVDA": 80.0}
        r = calculate_portfolio_tax(mgr, prices, 0.26)
        pos = r["positions"][0]
        assert pos["unrealized_gain"] == -100.0
        assert pos["tax_if_sold"] == 0

    def test_portfolio_with_gold(self):
        mgr = PortfolioManager(state_file=None)
        mgr.add_gold_transaction(10.0, 50.0, "BUY")
        prices = {"GOLD": 60.0}
        r = calculate_portfolio_tax(mgr, prices, 0.26)
        gold_pos = [p for p in r["positions"] if p["ticker"] == "GOLD"][0]
        assert gold_pos["unrealized_gain"] == 100.0
        assert gold_pos["tax_if_sold"] == 26.0

    def test_missing_price(self):
        mgr = PortfolioManager(state_file=None)
        mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA"})
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")
        r = calculate_portfolio_tax(mgr, {}, 0.26)
        pos = r["positions"][0]
        assert pos["current_price"] is None
        assert pos["note"] == "Prezzo non fornito"


class TestTaxCli:
    def test_gain_cli(self):
        result = subprocess.run(
            ["python3", SCRIPT, "--gain", "1000", "--rate", "0.26"],
            capture_output=True, text=True, timeout=10,
        )
        data = json.loads(result.stdout)
        assert result.returncode == 0
        assert data["tax_amount"] == 260

    def test_portfolio_cli_with_state_file(self, tmp_portfolio_file):
        from core.portfolio_manager import PortfolioManager
        mgr = PortfolioManager(state_file=tmp_portfolio_file)
        mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA"})
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")

        result = subprocess.run(
            ["python3", SCRIPT, "--portfolio",
             "--prices", '{"NVDA":150}',
             "--state-file", str(tmp_portfolio_file)],
            capture_output=True, text=True, timeout=10,
        )
        data = json.loads(result.stdout)
        assert result.returncode == 0
        assert data["status"] == "ok"
        assert data["totals"]["unrealized_gain"] == 250.0
        assert "nota_minusvalenze" in data
        assert "Art. 68 TUIR" in data["nota_minusvalenze"]

    def test_gain_cli(self):
        result = subprocess.run(
            ["python3", SCRIPT, "--gain", "500"],
            capture_output=True, text=True, timeout=10,
        )
        data = json.loads(result.stdout)
        assert result.returncode == 0
        assert data["tax_amount"] == 130.0
