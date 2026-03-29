"""Test per core/portfolio_manager.py — logica finanziaria core."""

import json
import pytest
from pathlib import Path
from core.portfolio_manager import PortfolioManager, Holding


class TestHolding:
    def test_avg_price(self):
        h = Holding("NVDA", 5, 500.0)
        assert h.avg_price == 100.0

    def test_avg_price_zero_units(self):
        h = Holding("NVDA", 0, 0.0)
        assert h.avg_price == 0.0


class TestEquityBuy:
    def test_create_position(self, empty_portfolio):
        mgr = empty_portfolio
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")
        h = mgr.get_holding("NVDA")
        assert h.units == 5.0
        assert h.total_cost == 500.0
        assert h.avg_price == 100.0

    def test_accumulate_position(self, portfolio_with_equity):
        mgr = portfolio_with_equity
        mgr.add_equity_transaction("NVDA", 3.0, 120.0, "BUY")
        h = mgr.get_holding("NVDA")
        assert h.units == 8.0
        assert h.total_cost == 860.0  # 500 + 360
        assert h.avg_price == pytest.approx(107.5)

    def test_updates_total_invested(self, empty_portfolio):
        mgr = empty_portfolio
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")
        assert mgr.get_cash_invested() == 500.0
        mgr.add_equity_transaction("NVDA", 2.0, 100.0, "BUY")
        assert mgr.get_cash_invested() == 700.0

    def test_records_history(self, empty_portfolio):
        mgr = empty_portfolio
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")
        history = mgr.get_history()
        assert len(history) == 1
        assert history[0]["action"] == "BUY"
        assert history[0]["ticker"] == "NVDA"
        assert history[0]["units"] == 5.0
        assert history[0]["amount"] == 500.0


class TestEquitySell:
    def test_partial_sell(self, portfolio_with_equity):
        mgr = portfolio_with_equity
        mgr.add_equity_transaction("NVDA", 2.0, 150.0, "SELL", gain_eur=100.0)
        h = mgr.get_holding("NVDA")
        assert h.units == 3.0
        # Cost basis ridotta proporzionalmente: 500 * (3/5) = 300
        assert h.total_cost == pytest.approx(300.0)

    def test_total_sell_cleanup(self, portfolio_with_equity):
        mgr = portfolio_with_equity
        mgr.add_equity_transaction("NVDA", 5.0, 150.0, "SELL", gain_eur=250.0)
        h = mgr.get_holding("NVDA")
        assert h.units == 0
        assert "NVDA" not in mgr.get_tickers()

    def test_sell_more_than_owned_raises(self, portfolio_with_equity):
        with pytest.raises(ValueError, match="Vendita"):
            portfolio_with_equity.add_equity_transaction("NVDA", 10.0, 150.0, "SELL")

    def test_sell_tracks_gain_and_cash_out(self, portfolio_with_equity):
        mgr = portfolio_with_equity
        mgr.add_equity_transaction("NVDA", 2.0, 150.0, "SELL", gain_eur=100.0, taxes_paid=26.0)
        assert mgr.total_cash_out == 300.0  # 2 * 150
        assert mgr.total_realized_gains == 100.0
        assert mgr.total_taxes_paid == 26.0

    def test_sell_negative_gain_not_tracked(self, portfolio_with_equity):
        mgr = portfolio_with_equity
        mgr.add_equity_transaction("NVDA", 2.0, 80.0, "SELL", gain_eur=-40.0)
        assert mgr.total_realized_gains == 0  # gain negativo non tracciato


class TestGoldTransactions:
    def test_buy_gold(self, empty_portfolio):
        mgr = empty_portfolio
        mgr.add_gold_transaction(10.0, 50.0, "BUY")
        g = mgr.get_gold_holding()
        assert g.units == 10.0
        assert g.total_cost == 500.0
        assert mgr.get_cash_invested() == 500.0

    def test_sell_gold_partial(self, portfolio_with_gold):
        mgr = portfolio_with_gold
        mgr.add_gold_transaction(3.0, 60.0, "SELL", gain_eur=30.0)
        g = mgr.get_gold_holding()
        assert g.units == 7.0
        assert g.total_cost == pytest.approx(350.0)  # 500 * (7/10)
        assert mgr.total_cash_out == 180.0

    def test_sell_gold_more_than_owned_raises(self, portfolio_with_gold):
        with pytest.raises(ValueError, match="Vendita"):
            portfolio_with_gold.add_gold_transaction(15.0, 60.0, "SELL")


class TestValidation:
    def test_clean_state_valid(self, empty_portfolio):
        errors = empty_portfolio.validate()
        assert errors == []

    def test_negative_units(self, empty_portfolio):
        mgr = empty_portfolio
        mgr._state["equity_units"]["BAD"] = -5
        errors = mgr.validate()
        assert any("units negative" in e for e in errors)

    def test_orphan_cost_basis(self, empty_portfolio):
        mgr = empty_portfolio
        mgr._state["equity_cost_basis"]["ORPHAN"] = 100
        errors = mgr.validate()
        assert any("orphan cost_basis" in e for e in errors)

    def test_missing_metadata(self, empty_portfolio):
        mgr = empty_portfolio
        mgr._state["equity_units"]["NVDA"] = 5
        mgr._state["equity_cost_basis"]["NVDA"] = 500
        errors = mgr.validate()
        assert any("missing metadata" in e for e in errors)

    def test_negative_total_invested(self, empty_portfolio):
        mgr = empty_portfolio
        mgr._state["total_invested"] = -100
        errors = mgr.validate()
        assert any("total_invested negativo" in e for e in errors)

    def test_portfolio_with_equity_valid(self, portfolio_with_equity):
        errors = portfolio_with_equity.validate()
        assert errors == []


class TestRecalculation:
    def test_empty_history(self, empty_portfolio):
        result = empty_portfolio.recalculate_totals()
        assert result["total_invested"] == 0
        assert result["total_cash_out"] == 0
        assert result["total_realized_gains"] == 0

    def test_only_buys(self, empty_portfolio):
        mgr = empty_portfolio
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")
        mgr.add_equity_transaction("NVDA", 3.0, 120.0, "BUY")
        result = mgr.recalculate_totals()
        assert result["total_invested"] == 860.0

    def test_buy_and_sell_with_gain(self, empty_portfolio):
        mgr = empty_portfolio
        mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA"})
        mgr.add_equity_transaction("NVDA", 10.0, 100.0, "BUY")
        mgr.add_equity_transaction("NVDA", 5.0, 150.0, "SELL", gain_eur=250.0, taxes_paid=65.0)
        result = mgr.recalculate_totals()
        assert result["total_invested"] == 1000.0
        assert result["total_cash_out"] == 750.0
        assert result["total_realized_gains"] == 250.0
        assert result["total_taxes_paid"] == 65.0


class TestRotation:
    def test_rotation_100pct(self, portfolio_with_equity):
        mgr = portfolio_with_equity
        result = mgr.execute_rotation(
            "NVDA", "AMD", 150.0, 120.0,
            {"name": "AMD", "buy_type": "rotation"},
            eur_usd_rate=0.92,
        )
        assert result is not None
        assert result["old_ticker"] == "NVDA"
        assert result["new_ticker"] == "AMD"
        assert "NVDA" not in mgr.get_tickers()
        assert "AMD" in mgr.get_tickers()

    def test_rotation_with_taxes(self, portfolio_with_equity):
        mgr = portfolio_with_equity
        result = mgr.execute_rotation(
            "NVDA", "AMD", 150.0, 120.0,
            {"name": "AMD"},
            eur_usd_rate=0.92,
            tax_rate=0.26,
        )
        # gain = 5*150 - 500 = 250, tax = 65
        assert result["gain_eur"] == 250.0
        assert result["taxes_paid_eur"] == 65.0
        assert result["net_proceeds_eur"] == pytest.approx(685.0)

    def test_rotation_nonexistent_ticker(self, empty_portfolio):
        result = empty_portfolio.execute_rotation(
            "FAKE", "AMD", 100.0, 100.0,
            {"name": "AMD"},
            eur_usd_rate=0.92,
        )
        assert result is None

    def test_rotation_preserves_total_invested(self, portfolio_with_equity):
        mgr = portfolio_with_equity
        original = mgr.get_cash_invested()
        mgr.execute_rotation(
            "NVDA", "AMD", 150.0, 120.0,
            {"name": "AMD"},
            eur_usd_rate=0.92,
        )
        assert mgr.get_cash_invested() == original


class TestPersistence:
    def test_save_load_roundtrip(self, tmp_portfolio_file):
        mgr = PortfolioManager(state_file=tmp_portfolio_file)
        mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA"})
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")

        mgr2 = PortfolioManager(state_file=tmp_portfolio_file)
        h = mgr2.get_holding("NVDA")
        assert h.units == 5.0
        assert h.total_cost == 500.0

    def test_backup_created(self, tmp_portfolio_file):
        mgr = PortfolioManager(state_file=tmp_portfolio_file)
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")  # prima save
        mgr.add_equity_transaction("NVDA", 2.0, 100.0, "BUY")  # seconda save, crea .bak
        bak = Path(str(tmp_portfolio_file) + ".bak")
        assert bak.exists()

    def test_reset(self, tmp_portfolio_file):
        mgr = PortfolioManager(state_file=tmp_portfolio_file)
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")
        mgr.reset()
        assert mgr.get_holding("NVDA").units == 0
        assert mgr.get_cash_invested() == 0


class TestExecutePurchase:
    def test_monthly_purchase_split(self, empty_portfolio):
        mgr = empty_portfolio
        mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA"})
        result = mgr.execute_purchase(
            monthly_investment=1000.0,
            gold_alloc=0.15,
            eq_weights={"NVDA": 1.0},
            gold_etc_price=50.0,
            equity_prices={"NVDA": 100.0},
        )
        assert result["gold_amount"] == 150.0
        assert result["equity_amount"] == 850.0

        g = mgr.get_gold_holding()
        assert g.units == pytest.approx(3.0)  # 150/50
        h = mgr.get_holding("NVDA")
        assert h.units == pytest.approx(8.5)  # 850/100


class TestEdgeCases:
    def test_sell_to_zero_cleans_up(self, portfolio_with_equity):
        mgr = portfolio_with_equity
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "SELL")
        assert "NVDA" not in mgr._state.get("equity_units", {})
        assert "NVDA" not in mgr._state.get("equity_cost_basis", {})
        assert "NVDA" not in mgr.get_tickers()

    def test_transaction_with_fee(self, empty_portfolio):
        mgr = empty_portfolio
        mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY", fee=2.50)
        h = mgr.get_history()
        assert h[0]["fee"] == 2.50

    def test_record_custom_event(self, empty_portfolio):
        mgr = empty_portfolio
        mgr.record_event("REVIEW", {"month": "2026-03", "notes": "ok"})
        history = mgr.get_history()
        assert len(history) == 1
        assert history[0]["type"] == "REVIEW"

    def test_net_cost_basis(self, portfolio_diversified):
        mgr = portfolio_diversified
        # equity: 10*100=1000, gold: 5*50=250
        assert mgr.net_cost_basis == 1250.0

    def test_gold_sold_cycle_property(self, empty_portfolio):
        mgr = empty_portfolio
        assert mgr.gold_sold_cycle is False
        mgr.gold_sold_cycle = True
        assert mgr.gold_sold_cycle is True

    def test_get_all_holdings_excludes_zero(self, portfolio_with_equity):
        mgr = portfolio_with_equity
        mgr.add_equity_transaction("NVDA", 5.0, 150.0, "SELL")
        assert len(mgr.get_all_holdings()) == 0
