#!/usr/bin/env python3
"""
Stock Advisor — Raccomandazioni titoli per profilo di rischio.
Output JSON su stdout. Exit code 0=ok, 1=errore.

Uso:
  python3 scripts/stock_advisor.py --profile balanced
  python3 scripts/stock_advisor.py --profile conservative --top 5
  python3 scripts/stock_advisor.py --profile aggressive --scan-file test.json
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.data_fetcher import fetch_scan_data
from core.scanner_utils import normalize_candidate, sort_stocks

STATE_FILE = ROOT / "portfolio_state.json"

PROFILES = {
    "conservative": {
        "description": "Conservativo: stabilita', dividendi, bassa volatilita'",
        "scanners": ["quality", "fallen"],
        "min_clenow": 50,
        "require_defensive": True,
    },
    "balanced": {
        "description": "Bilanciato: mix crescita e sicurezza",
        "scanners": ["top_picks", "dips", "quality"],
        "min_clenow": 30,
        "require_defensive": False,
    },
    "aggressive": {
        "description": "Aggressivo: massima crescita, accetta volatilita'",
        "scanners": ["growth", "retracement", "dips"],
        "min_clenow": 15,
        "require_defensive": False,
    },
}


def output_json(data, exit_code=0):
    print(json.dumps(data, indent=2, default=str))
    sys.exit(exit_code)


def output_error(msg):
    output_json({"error": msg}, exit_code=1)


def passes_defensive_filter(stock):
    """Verifica filtri defensivi: margin>0, ROE>15%, CR>0.8, D/E<300%."""
    margins = stock.get("profit_margins")
    roe = stock.get("roe")
    cr = stock.get("current_ratio")
    de = stock.get("debt_equity")

    if margins is not None and margins <= 0:
        return False
    if roe is not None and roe < 0.15:
        return False
    if cr is not None and cr < 0.8:
        return False
    if de is not None and de > 3.0:
        return False
    return True


def filter_stocks_for_profile(scan_data, profile_name, portfolio_tickers=None):
    """Filtra candidati in base al profilo di rischio."""
    profile = PROFILES[profile_name]
    portfolio_set = set(portfolio_tickers or [])
    candidates = []
    seen = set()

    for scanner_name in profile["scanners"]:
        for stock in scan_data.get(scanner_name, []):
            normalized = normalize_candidate(stock, scanner_name)
            ticker = normalized["ticker"]

            if ticker in seen or ticker in portfolio_set:
                continue
            seen.add(ticker)

            # Clenow minimo
            clenow = normalized.get("clenow") or 0
            if clenow < profile["min_clenow"]:
                continue

            # Earnings quality minima
            eq = normalized.get("earnings_quality")
            if eq is not None and eq < 0.5:
                continue

            # Filtro defensivo per conservative
            if profile["require_defensive"]:
                if not normalized.get("defensive_ok", False):
                    continue
                if not passes_defensive_filter(normalized):
                    continue

            candidates.append(normalized)

    return candidates


def rank_candidates(candidates, profile_name):
    """Ordina candidati per Clenow desc, tiebreak wyckoff_phase_score."""
    return sorted(
        candidates,
        key=lambda s: (
            s.get("clenow") or 0,
            s.get("wyckoff_phase_score") or 0,
        ),
        reverse=True,
    )


def apply_pe_switch(ranked):
    """P/E Switch: se avg P/E < 70 -> top 1 (growth), altrimenti top 2 (value)."""
    if not ranked:
        return [], "N/A", None

    pe_values = []
    for s in ranked:
        pe = s.get("trailing_pe")
        if pe is not None and pe > 0:
            pe_values.append(pe)

    if not pe_values:
        avg_pe = 0
    else:
        avg_pe = sum(pe_values) / len(pe_values)

    if avg_pe < 70:
        mode = "growth"
        top_n = 1
    else:
        mode = "value"
        top_n = 2

    return ranked[:top_n], mode, round(avg_pe, 1)


def assess_market_conditions(timing):
    """Valuta condizioni di mercato per sizing."""
    if not timing:
        return {"verdict": "GIALLO", "sizing_factor": 0.75, "risk_layer": "WARNING",
                "warning": "Dati timing mancanti"}

    verdict = timing.get("verdict", "GIALLO")
    crash = timing.get("crash_check", {})
    total_warnings = crash.get("total", 0)

    if total_warnings >= 4:
        risk_layer = "ALLARME"
        sizing_factor = 0.5
    elif total_warnings >= 3:
        risk_layer = "WARNING"
        sizing_factor = 0.75
    else:
        risk_layer = "NORMALE"
        sizing_factor = 1.0

    warning = None
    if risk_layer == "ALLARME":
        warning = "Rischio elevato: ridurre esposizione growth del 50%, trasferire a oro"
    elif risk_layer == "WARNING":
        warning = "Rischio moderato: ridurre esposizione growth del 25%, trasferire a oro"

    return {
        "verdict": verdict,
        "sizing_factor": sizing_factor,
        "risk_layer": risk_layer,
        "warning": warning,
    }


def build_recommendation(candidates, market, gold_check, top_n):
    """Costruisce output raccomandazione finale."""
    ranked = rank_candidates(candidates, None)
    pe_selected, pe_mode, avg_pe = apply_pe_switch(ranked)

    # Se top_n specificato, usa quello; altrimenti usa PE switch
    if top_n and top_n > 0:
        final = ranked[:top_n]
    else:
        final = pe_selected

    recommendations = []
    for stock in final:
        rec = {
            "ticker": stock["ticker"],
            "name": stock["name"],
            "source": stock["source"],
            "rating": stock["rating"],
            "clenow": stock.get("clenow"),
            "wyckoff_phase": stock.get("wyckoff_phase"),
            "trailing_pe": stock.get("trailing_pe"),
            "forward_pe": stock.get("forward_pe"),
            "defensive_ok": stock.get("defensive_ok"),
            "description": stock.get("description", ""),
            "pro": stock.get("pro", []),
            "con": stock.get("con", []),
        }
        # Sizing adjustment
        if market["sizing_factor"] < 1.0:
            rec["sizing_note"] = f"Sizing ridotto a {market['sizing_factor']*100:.0f}% per risk layer {market['risk_layer']}"
        recommendations.append(rec)

    return {
        "recommendations": recommendations,
        "pe_switch": {
            "mode": pe_mode,
            "avg_pe": avg_pe,
            "selected_count": len(pe_selected),
        },
        "total_candidates": len(candidates),
    }


def _load_portfolio_tickers(state_file):
    """Carica ticker dal portfolio."""
    path = Path(state_file)
    if path.exists():
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
            return list(state.get("equity_units", {}).keys())
        except (json.JSONDecodeError, KeyError):
            pass
    return []


def main():
    parser = argparse.ArgumentParser(description="Stock Advisor CLI")
    parser.add_argument("--profile", required=True, choices=list(PROFILES.keys()),
                        help="Profilo di rischio")
    parser.add_argument("--top", type=int, default=5,
                        help="Numero massimo di raccomandazioni (default: 5)")
    parser.add_argument("--portfolio-file", type=str, default=str(STATE_FILE),
                        help="Path al file portfolio")
    parser.add_argument("--scan-file", type=str,
                        help="File locale JSON (per test)")
    parser.add_argument("--force-refresh", action="store_true",
                        help="Ignora cache")

    args = parser.parse_args()

    try:
        data, freshness_warning = fetch_scan_data(
            scan_file=args.scan_file,
            force_refresh=args.force_refresh,
        )
    except Exception as e:
        output_error(f"Errore fetch dati: {e}")

    portfolio_tickers = _load_portfolio_tickers(args.portfolio_file)
    candidates = filter_stocks_for_profile(data, args.profile, portfolio_tickers)

    timing = data.get("timing", {})
    market = assess_market_conditions(timing)
    gold_check = timing.get("gold_check", {})

    result = build_recommendation(candidates, market, gold_check, args.top)

    output_json({
        "status": "ok",
        "profile": args.profile,
        "profile_description": PROFILES[args.profile]["description"],
        "market": market,
        "gold": {
            "deviation_pct": gold_check.get("deviation_pct"),
            "allocation_pct": gold_check.get("allocation_pct"),
            "action": gold_check.get("action", ""),
        },
        **result,
        "excluded_portfolio_tickers": portfolio_tickers,
        "freshness_warning": freshness_warning,
    })


if __name__ == "__main__":
    main()
