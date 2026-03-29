"""Test per scripts/rebalance_calc.py — funzioni pure + integration CLI."""

import json
import subprocess
import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.rebalance_calc import (
    calculate_rebalance,
    suggest_actions,
    calculate_budget_allocation,
    PROFILES,
)

SCRIPT = str(Path(__file__).resolve().parent.parent / "scripts" / "rebalance_calc.py")


class TestCalculateRebalance:
    def test_balanced_portfolio(self):
        # 80% equity 20% gold = gia' bilanciato per balanced (80/15/5)
        r = calculate_rebalance(800, 200, "balanced")
        assert r["total_value"] == 1000
        assert r["current_pcts"]["equity"] == 0.8
        assert r["current_pcts"]["gold"] == 0.2
        assert r["target_pcts"]["equity"] == 0.80
        assert r["target_pcts"]["gold"] == 0.15

    def test_all_equity(self):
        r = calculate_rebalance(1000, 0, "balanced")
        assert r["current_pcts"]["equity"] == 1.0
        assert r["current_pcts"]["gold"] == 0.0
        assert r["deltas"]["gold"] == 150.0  # target 15% di 1000

    def test_all_gold(self):
        r = calculate_rebalance(0, 1000, "balanced")
        assert r["deltas"]["equity"] == 800.0
        assert r["deltas"]["gold"] == pytest.approx(-850.0)

    def test_zero_portfolio(self):
        r = calculate_rebalance(0, 0, "balanced")
        assert r is None


class TestCalculateRebalanceProfiles:
    @pytest.mark.parametrize("profile_name", ["conservative", "balanced", "aggressive"])
    def test_allocations_sum_to_one(self, profile_name):
        profile = PROFILES[profile_name]
        total = profile["equity_target"] + profile["gold_target"] + profile["cash_target"]
        assert total == pytest.approx(1.0)

    @pytest.mark.parametrize("profile_name", ["conservative", "balanced", "aggressive"])
    def test_rebalance_returns_correct_targets(self, profile_name):
        r = calculate_rebalance(500, 500, profile_name)
        profile = PROFILES[profile_name]
        assert r["target_pcts"]["equity"] == profile["equity_target"]
        assert r["target_pcts"]["gold"] == profile["gold_target"]


class TestSuggestActions:
    def test_buy_gold_needed(self):
        actions = suggest_actions(
            equity_delta=0, gold_delta=200,
            current_pcts={"equity": 0.9, "gold": 0.1},
            target_pcts={"equity": 0.80, "gold": 0.15},
        )
        assert any(a["action"] == "BUY_GOLD" for a in actions)

    def test_reduce_gold(self):
        actions = suggest_actions(
            equity_delta=0, gold_delta=-200,
            current_pcts={"equity": 0.6, "gold": 0.4},
            target_pcts={"equity": 0.80, "gold": 0.15},
        )
        assert any(a["action"] == "REDUCE_GOLD" for a in actions)

    def test_within_threshold_hold(self):
        actions = suggest_actions(
            equity_delta=30, gold_delta=-20,
            current_pcts={"equity": 0.79, "gold": 0.16},
            target_pcts={"equity": 0.80, "gold": 0.15},
        )
        assert actions[0]["action"] == "HOLD"

    def test_threshold_50_eur(self):
        # Esattamente 50 non triggera (serve > 50)
        actions = suggest_actions(
            equity_delta=50, gold_delta=50,
            current_pcts={"equity": 0.75, "gold": 0.10},
            target_pcts={"equity": 0.80, "gold": 0.15},
        )
        assert actions[0]["action"] == "HOLD"


class TestBudgetAllocation:
    def test_balanced_budget(self):
        r = calculate_budget_allocation(1000, "balanced")
        assert r["allocate_gold"] == 150.0
        assert r["allocate_equity"] == 800.0
        assert r["monthly_budget"] == 1000

    def test_conservative_budget(self):
        r = calculate_budget_allocation(1000, "conservative")
        assert r["allocate_gold"] == 200.0
        assert r["allocate_equity"] == 700.0

    def test_aggressive_budget(self):
        r = calculate_budget_allocation(1000, "aggressive")
        assert r["allocate_gold"] == 100.0
        assert r["allocate_equity"] == 900.0


class TestRebalanceCli:
    def test_cli_balanced(self, tmp_portfolio_file):
        # Crea portfolio
        from core.portfolio_manager import PortfolioManager
        mgr = PortfolioManager(state_file=tmp_portfolio_file)
        mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA"})
        mgr.add_equity_transaction("NVDA", 10.0, 100.0, "BUY")
        mgr.add_gold_transaction(5.0, 50.0, "BUY")

        result = subprocess.run(
            ["python3", SCRIPT,
             "--profile", "balanced",
             "--prices", '{"NVDA":150,"GOLD":60}',
             "--state-file", str(tmp_portfolio_file)],
            capture_output=True, text=True, timeout=10,
        )
        data = json.loads(result.stdout)
        assert result.returncode == 0
        assert data["status"] == "ok"
        assert data["profile"] == "balanced"
        assert "suggested_actions" in data

    def test_cli_with_budget(self, tmp_portfolio_file):
        from core.portfolio_manager import PortfolioManager
        mgr = PortfolioManager(state_file=tmp_portfolio_file)
        mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA"})
        mgr.add_equity_transaction("NVDA", 10.0, 100.0, "BUY")

        result = subprocess.run(
            ["python3", SCRIPT,
             "--profile", "balanced",
             "--prices", '{"NVDA":150}',
             "--budget", "1000",
             "--state-file", str(tmp_portfolio_file)],
            capture_output=True, text=True, timeout=10,
        )
        data = json.loads(result.stdout)
        assert result.returncode == 0
        assert data["budget_suggestion"] is not None
        assert data["budget_suggestion"]["monthly_budget"] == 1000

    def test_cli_file_not_found(self, tmp_path):
        fake = tmp_path / "nonexistent.json"
        result = subprocess.run(
            ["python3", SCRIPT,
             "--profile", "balanced",
             "--prices", '{"NVDA":100}',
             "--state-file", str(fake)],
            capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 1
