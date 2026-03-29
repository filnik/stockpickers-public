#!/usr/bin/env python3
"""
Market Scanner — Navigazione e filtro opportunita' dai scanner StockPickers.
Output JSON su stdout. Exit code 0=ok, 1=errore.

Uso:
  python3 scripts/market_scanner.py --scanner quality
  python3 scripts/market_scanner.py --scanner all --sector Technology --min-clenow 100
  python3 scripts/market_scanner.py --scanner dips --sort drop_pct --defensive-only
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.data_fetcher import fetch_scan_data
from core.scanner_utils import (
    normalize_candidate,
    filter_by_sector,
    filter_by_clenow_min,
    filter_by_defensive,
    filter_by_wyckoff_accumulation,
    sort_stocks,
)

SCANNER_NAMES = ["top_picks", "dips", "quality", "growth", "fallen", "retracement", "all"]
SORT_KEYS = ["clenow", "drop_pct", "expected_growth", "upside_pct", "rating"]
STATE_FILE = ROOT / "portfolio_state.json"


def output_json(data, exit_code=0):
    print(json.dumps(data, indent=2, default=str))
    sys.exit(exit_code)


def output_error(msg):
    output_json({"error": msg}, exit_code=1)


def get_scanner_stocks(scan_data, scanner_name):
    """Ritorna lista normalizzata di stocks da uno o tutti gli scanner."""
    if scanner_name == "all":
        seen = set()
        result = []
        for name in ["top_picks", "dips", "quality", "growth", "fallen", "retracement"]:
            for stock in scan_data.get(name, []):
                normalized = normalize_candidate(stock, name)
                ticker = normalized["ticker"]
                if ticker not in seen:
                    seen.add(ticker)
                    result.append(normalized)
        return result
    else:
        return [normalize_candidate(s, scanner_name) for s in scan_data.get(scanner_name, [])]


def build_scanner_summary(scan_data):
    """Conteggi per ogni lista scanner."""
    return {
        name: len(scan_data.get(name, []))
        for name in ["top_picks", "dips", "quality", "growth", "fallen", "retracement"]
    }


def annotate_portfolio(stocks, portfolio_tickers):
    """Aggiunge flag in_portfolio ai titoli gia' posseduti."""
    ptickers = set(portfolio_tickers)
    for stock in stocks:
        stock["in_portfolio"] = stock["ticker"] in ptickers
    return stocks


def _load_portfolio_tickers():
    """Carica ticker dal portfolio se disponibile."""
    if STATE_FILE.exists():
        try:
            state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            return list(state.get("equity_units", {}).keys())
        except (json.JSONDecodeError, KeyError):
            pass
    return []


def main():
    parser = argparse.ArgumentParser(description="Market Scanner CLI")
    parser.add_argument("--scanner", required=True, choices=SCANNER_NAMES,
                        help="Scanner da consultare")
    parser.add_argument("--sector", type=str,
                        help="Filtra per settore (partial match)")
    parser.add_argument("--min-clenow", type=float,
                        help="Clenow score minimo")
    parser.add_argument("--defensive-only", action="store_true",
                        help="Solo titoli defensive_ok=true")
    parser.add_argument("--wyckoff-accumulation", action="store_true",
                        help="Solo fase Accumulation")
    parser.add_argument("--sort", choices=SORT_KEYS, default="clenow",
                        help="Campo di ordinamento (default: clenow)")
    parser.add_argument("--top", type=int, default=20,
                        help="Numero massimo di risultati (default: 20)")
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

    stocks = get_scanner_stocks(data, args.scanner)

    # Applica filtri
    filters_applied = {}
    if args.sector:
        stocks = filter_by_sector(stocks, args.sector)
        filters_applied["sector"] = args.sector
    if args.min_clenow is not None:
        stocks = filter_by_clenow_min(stocks, args.min_clenow)
        filters_applied["min_clenow"] = args.min_clenow
    if args.defensive_only:
        stocks = filter_by_defensive(stocks)
        filters_applied["defensive_only"] = True
    if args.wyckoff_accumulation:
        stocks = filter_by_wyckoff_accumulation(stocks)
        filters_applied["wyckoff_accumulation"] = True

    # Ordinamento
    reverse = True
    if args.sort == "drop_pct":
        reverse = False  # Drop piu' profondo prima (piu' negativo)
    stocks = sort_stocks(stocks, args.sort, reverse=reverse)

    # Portfolio annotation
    portfolio_tickers = _load_portfolio_tickers()
    if portfolio_tickers:
        stocks = annotate_portfolio(stocks, portfolio_tickers)

    # Limita risultati
    stocks = stocks[:args.top]

    # Market context
    timing = data.get("timing", {})
    market_context = {
        "verdict": timing.get("verdict", ""),
        "algo_direction": timing.get("algo_flows", {}).get("direction", ""),
    }

    output_json({
        "status": "ok",
        "scanner": args.scanner,
        "filters": filters_applied,
        "summary": build_scanner_summary(data),
        "results_count": len(stocks),
        "results": stocks,
        "market_context": market_context,
        "freshness_warning": freshness_warning,
    })


if __name__ == "__main__":
    main()
