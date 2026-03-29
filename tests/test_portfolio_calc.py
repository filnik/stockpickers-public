"""Test integration per scripts/portfolio_calc.py — CLI via subprocess."""

import json
import subprocess
import pytest
from pathlib import Path

SCRIPT = str(Path(__file__).resolve().parent.parent / "scripts" / "portfolio_calc.py")


def run_cli(*args, state_file=None):
    """Helper: invoca portfolio_calc.py e ritorna (exit_code, parsed_json)."""
    cmd = ["python3", SCRIPT]
    cmd.extend(args)
    if state_file:
        cmd.extend(["--state-file", str(state_file)])
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        data = {"raw_stdout": result.stdout, "raw_stderr": result.stderr}
    return result.returncode, data


class TestStatus:
    def test_status_empty(self, tmp_portfolio_file):
        # Crea file vuoto valido
        tmp_portfolio_file.write_text("{}")
        code, data = run_cli("--status", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["status"] == "ok"
        assert data["equity_holdings"] == {}

    def test_status_after_buy(self, tmp_portfolio_file):
        run_cli("--buy", "NVDA", "5", "100", state_file=tmp_portfolio_file)
        code, data = run_cli("--status", state_file=tmp_portfolio_file)
        assert code == 0
        assert "NVDA" in data["equity_holdings"]
        assert data["equity_holdings"]["NVDA"]["units"] == 5.0


class TestBuySell:
    def test_buy_creates_position(self, tmp_portfolio_file):
        code, data = run_cli("--buy", "NVDA", "5", "100", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["action"] == "BUY"
        assert data["position"]["units"] == 5.0

    def test_sell_after_buy(self, tmp_portfolio_file):
        run_cli("--buy", "NVDA", "5", "100", state_file=tmp_portfolio_file)
        code, data = run_cli("--sell", "NVDA", "2", "150", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["action"] == "SELL"
        assert data["remaining"]["units"] == 3.0

    def test_sell_more_than_owned(self, tmp_portfolio_file):
        run_cli("--buy", "NVDA", "5", "100", state_file=tmp_portfolio_file)
        code, data = run_cli("--sell", "NVDA", "10", "150", state_file=tmp_portfolio_file)
        assert code == 1
        assert "error" in data


class TestGoldCli:
    def test_buy_gold(self, tmp_portfolio_file):
        code, data = run_cli("--buy-gold", "10", "50", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["action"] == "BUY_GOLD"
        assert data["position"]["units"] == 10.0

    def test_sell_gold(self, tmp_portfolio_file):
        run_cli("--buy-gold", "10", "50", state_file=tmp_portfolio_file)
        code, data = run_cli("--sell-gold", "3", "60", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["remaining"]["units"] == pytest.approx(7.0)


class TestValidateAndRecalc:
    def test_validate_clean(self, tmp_portfolio_file):
        run_cli("--buy", "NVDA", "5", "100", state_file=tmp_portfolio_file)
        code, data = run_cli("--validate", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["valid"] is True

    def test_history(self, tmp_portfolio_file):
        run_cli("--buy", "NVDA", "5", "100", state_file=tmp_portfolio_file)
        run_cli("--buy-gold", "3", "50", state_file=tmp_portfolio_file)
        code, data = run_cli("--history", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["total_transactions"] == 2

    def test_recalc(self, tmp_portfolio_file):
        run_cli("--buy", "NVDA", "5", "100", state_file=tmp_portfolio_file)
        code, data = run_cli("--recalc", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["recalculated"]["total_invested"] == 500.0


class TestTaxTracking:
    def test_sell_with_gain_tracks_taxes(self, tmp_portfolio_file):
        run_cli("--buy", "NVDA", "5", "100", state_file=tmp_portfolio_file)
        code, data = run_cli("--sell", "NVDA", "2", "150", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["gain_eur"] == 100.0
        assert data["taxes_paid"] == 26.0

    def test_sell_with_loss_no_taxes(self, tmp_portfolio_file):
        run_cli("--buy", "NVDA", "5", "100", state_file=tmp_portfolio_file)
        code, data = run_cli("--sell", "NVDA", "2", "80", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["gain_eur"] == -40.0
        assert data["taxes_paid"] == 0

    def test_sell_gold_with_gain_tracks_taxes(self, tmp_portfolio_file):
        run_cli("--buy-gold", "10", "50", state_file=tmp_portfolio_file)
        code, data = run_cli("--sell-gold", "5", "70", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["gain_eur"] == 100.0
        assert data["taxes_paid"] == 26.0

    def test_sell_gold_with_loss_no_taxes(self, tmp_portfolio_file):
        run_cli("--buy-gold", "10", "50", state_file=tmp_portfolio_file)
        code, data = run_cli("--sell-gold", "5", "40", state_file=tmp_portfolio_file)
        assert code == 0
        assert data["gain_eur"] == -50.0
        assert data["taxes_paid"] == 0


class TestErrors:
    def test_file_not_found(self, tmp_path):
        fake = tmp_path / "nonexistent.json"
        code, data = run_cli("--status", state_file=fake)
        assert code == 1
        assert "error" in data

    def test_sell_without_state_file(self, tmp_path):
        fake = tmp_path / "nonexistent.json"
        code, data = run_cli("--sell", "NVDA", "5", "100", state_file=fake)
        assert code == 1
        assert "error" in data

    def test_sell_gold_without_state_file(self, tmp_path):
        fake = tmp_path / "nonexistent.json"
        code, data = run_cli("--sell-gold", "5", "100", state_file=fake)
        assert code == 1
        assert "error" in data
