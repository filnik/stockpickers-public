"""Fixtures condivise per la test suite."""

import json
import pytest
from pathlib import Path
from core.portfolio_manager import PortfolioManager


@pytest.fixture
def empty_portfolio():
    """PortfolioManager in-memory senza posizioni."""
    return PortfolioManager(state_file=None)


@pytest.fixture
def portfolio_with_equity():
    """Portfolio con 5 NVDA @ 100 EUR."""
    mgr = PortfolioManager(state_file=None)
    mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA Corporation", "buy_type": "momentum"})
    mgr.add_equity_transaction("NVDA", 5.0, 100.0, "BUY")
    return mgr


@pytest.fixture
def portfolio_with_gold():
    """Portfolio con 10 units oro @ 50 EUR."""
    mgr = PortfolioManager(state_file=None)
    mgr.add_gold_transaction(10.0, 50.0, "BUY")
    return mgr


@pytest.fixture
def portfolio_diversified():
    """Portfolio con equity + gold per test rebalance."""
    mgr = PortfolioManager(state_file=None)
    mgr.set_ticker_metadata("NVDA", {"name": "NVIDIA Corporation", "buy_type": "momentum"})
    mgr.add_equity_transaction("NVDA", 10.0, 100.0, "BUY")
    mgr.add_gold_transaction(5.0, 50.0, "BUY")
    return mgr


@pytest.fixture
def tmp_portfolio_file(tmp_path):
    """Path a un file portfolio temporaneo."""
    return tmp_path / "portfolio_state.json"


@pytest.fixture
def sample_prices():
    """Dizionario prezzi per tax/rebalance."""
    return {"NVDA": 150.0, "GOLD": 60.0, "GLD": 60.0}


# --- Factory fixtures per scan data ---

def _make_top_pick(**overrides):
    """Crea un top_pick con valori default sensati."""
    base = {
        "ticker": "AAPL",
        "name": "Apple Inc.",
        "description": "Leader tech con ecosystem forte",
        "rating": "BUY",
        "source": "quality",
        "reason": "Strong fundamentals",
        "fundamentals": {"pe": 28, "fwd_pe": 25, "rev_growth": 0.08, "margins": 0.26, "roe": 1.5},
        "pro": ["Brand forte", "Cash flow solido"],
        "con": ["Crescita rallentata"],
        "algo_direction": "BUY",
        "algo_details": "Vol Control + CTA supportive",
        "next_earnings": {"date": "2026-04-25", "days_away": 34, "consensus": "beat", "note": ""},
    }
    base.update(overrides)
    return base


def _make_scanner_stock(source_list="quality", **overrides):
    """Crea uno stock scanner (dips/quality/growth/fallen/retracement) con default."""
    base = {
        "ticker": "MSFT",
        "name": "Microsoft Corporation",
        "price": 420.0,
        "market_cap": 3100000000000,
        "sector": "Technology",
        "industry": "Software",
        "trailing_pe": 35,
        "forward_pe": 30,
        "revenue_growth": 0.15,
        "profit_margins": 0.36,
        "roe": 0.40,
        "current_ratio": 1.8,
        "debt_equity": 0.35,
        "earnings_quality": 0.9,
        "fcf_yield": 0.03,
        "clenow": 120.0,
        "defensive_ok": True,
        "wyckoff_phase": "Accumulation",
        "wyckoff_phase_score": 0.8,
        "link": "https://investing.com/equities/microsoft",
        "analysis": {
            "rating": "BUY",
            "description": "Quality stock con momentum forte",
            "verdict": "Comprare",
            "pro": ["Margini crescenti", "Cloud leader"],
            "con": ["Valutazione alta"],
            "auto_generated": True,
        },
        "next_earnings": {"date": "2026-04-20", "days_away": 29},
    }
    # Campi specifici per lista
    if source_list == "dips":
        base.update({"drop_pct": -12.0, "high_val": 480.0, "recovery_pct": 3.0,
                      "stabilized": True, "close_position": 0.6, "mom_pct": 2.0, "is_strong": True})
    elif source_list == "growth":
        base.update({"expected_growth": 1.5})
    elif source_list == "fallen":
        base.update({"rsi": 22.0, "drop_pct": -25.0, "high_52w": 560.0,
                      "defensive_reason": "", "volume_warning": False, "strategy": "bounce"})
    elif source_list == "retracement":
        base.update({"drop_pct": -18.0, "high_52w": 510.0, "target_price": 500.0,
                      "upside_pct": 19.0, "mom_pct": 1.5})
    elif source_list == "quality":
        base.update({"peg": 0.3, "roic": 0.25, "volume_strength": "high",
                      "volume_signals": ["above_avg"]})
    base.update(overrides)
    return base


def _make_timing(**overrides):
    """Crea un oggetto timing completo con default."""
    base = {
        "verdict": "VERDE",
        "verdict_label": "COMPRA",
        "summary": "Condizioni favorevoli per acquisti",
        "crash_check": {
            "total": 1,
            "indicators": [
                {"name": "VIX", "value": 15.0, "color": "GREEN"},
                {"name": "Buffett Indicator", "value": 180.0, "color": "WARNING"},
                {"name": "CAPE", "value": 33.0, "color": "GREEN"},
                {"name": "Credit Spread", "value": 1.2, "color": "GREEN"},
                {"name": "Oil Shock", "value": 72.0, "color": "GREEN"},
                {"name": "Gold Stress", "value": 2900, "color": "GREEN"},
                {"name": "Crash Detection", "value": "none", "color": "GREEN"},
                {"name": "Yield Curve", "value": 0.3, "color": "GREEN"},
            ],
        },
        "algo_flows": {
            "net_flow_billions": 2.5,
            "direction": "BUY",
            "cascade_risk": "LOW",
            "signals": [
                {"algo": "Vol Control", "direction": "BUY", "flow": 1.2, "confidence": "HIGH",
                 "detail": "VIX stabile, riallocazione equity"},
                {"algo": "CTA", "direction": "BUY", "flow": 0.8, "confidence": "MEDIUM",
                 "detail": "Trend momentum positivo"},
            ],
        },
        "algo_explainer": "<p>Flussi positivi</p>",
        "gold_check": {
            "gold_price": 2900,
            "fair_value": 2600,
            "deviation_pct": 11.5,
            "status": "FAIR",
            "allocation_pct": 10,
            "should_sell": False,
            "action": "DCA normale",
        },
        "geopolitica": {
            "summary": "Tensioni moderate ma gestibili",
            "conflicts": [
                {"name": "Ukraine-Russia", "status": "ongoing", "phase": "stalemate",
                 "market_impact": "LOW", "color": "YELLOW"},
            ],
        },
        "trump_cycles": [
            {
                "name": "Tariffs China",
                "type": "trade",
                "step": 7,
                "total_steps": 10,
                "next_step": "Deal framework",
                "timing": "2-4 weeks",
                "impact": "MEDIUM",
                "steps_detail": [],
                "predictions": [
                    {"actor": "Trump", "action": "Announce deal framework",
                     "probability": "65%", "timing": "2-4 weeks", "market_impact": "POSITIVE"},
                ],
            },
        ],
    }
    base.update(overrides)
    return base


@pytest.fixture
def sample_scan_data():
    """Full scan data completo per test."""
    return {
        "generated": "2026-03-22T10:00:00Z",
        "timing": _make_timing(),
        "outlook": {
            "direction": "BULLISH",
            "summary": "Mercato in fase di espansione",
            "scenarios": [
                {"name": "Base", "probability": "60%", "description": "Crescita moderata"},
                {"name": "Bull", "probability": "25%", "description": "Rally forte"},
                {"name": "Bear", "probability": "15%", "description": "Correzione 10-15%"},
            ],
            "action_items": ["DCA su quality", "Mantenere esposizione oro"],
        },
        "levels_to_watch": [
            {"level": "S&P 500", "value": 5800, "significance": "Supporto chiave",
             "scenario": "Se rotto, target 5600"},
        ],
        "top_picks": [
            _make_top_pick(),
            _make_top_pick(ticker="GOOGL", name="Alphabet Inc.", rating="STRONG BUY",
                           fundamentals={"pe": 22, "fwd_pe": 19, "rev_growth": 0.14,
                                         "margins": 0.28, "roe": 0.30}),
        ],
        "dips": [
            _make_scanner_stock("dips", ticker="AMZN", name="Amazon.com",
                                sector="Consumer Cyclical", drop_pct=-10.0, clenow=85.0),
        ],
        "quality": [
            _make_scanner_stock("quality", ticker="MSFT", name="Microsoft Corporation"),
            _make_scanner_stock("quality", ticker="V", name="Visa Inc.", sector="Financial Services",
                                clenow=95.0, peg=0.4),
        ],
        "growth": [
            _make_scanner_stock("growth", ticker="PLTR", name="Palantir Technologies",
                                sector="Technology", clenow=250.0, expected_growth=2.1,
                                defensive_ok=False, earnings_quality=0.4),
        ],
        "fallen": [
            _make_scanner_stock("fallen", ticker="PYPL", name="PayPal Holdings",
                                sector="Financial Services", clenow=45.0, rsi=20.0,
                                drop_pct=-30.0, defensive_ok=True),
        ],
        "retracement": [
            _make_scanner_stock("retracement", ticker="CRM", name="Salesforce",
                                sector="Technology", clenow=70.0, drop_pct=-16.0,
                                upside_pct=22.0),
        ],
    }


@pytest.fixture
def scan_file(tmp_path, sample_scan_data):
    """Salva sample_scan_data su disco e ritorna il path."""
    path = tmp_path / "test_scan.json"
    path.write_text(json.dumps(sample_scan_data), encoding="utf-8")
    return path


@pytest.fixture
def tmp_watchlist_file(tmp_path):
    """Path a un file watchlist temporaneo."""
    return tmp_path / "watchlist.json"
