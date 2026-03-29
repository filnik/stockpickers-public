#!/usr/bin/env python3
"""
Tax Calculator — Calcoli fiscali per capital gains.
Output JSON su stdout. Exit code 0=ok, 1=errore.

Uso:
  python3 scripts/tax_calc.py --gain 1000 --rate 0.26
  python3 scripts/tax_calc.py --portfolio --prices '{"NVDA":130,"GLD":55}'
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

STATE_FILE = ROOT / "portfolio_state.json"


def output_json(data, exit_code=0):
    print(json.dumps(data, indent=2, default=str))
    sys.exit(exit_code)


def output_error(msg):
    output_json({"error": msg}, exit_code=1)


def calculate_tax(gain, rate=0.26):
    """Calcola tassa su capital gain. Funzione pura, testabile."""
    tax = gain * rate if gain > 0 else 0
    net = gain - tax
    return {
        "gross_gain": round(gain, 2),
        "tax_rate": rate,
        "tax_amount": round(tax, 2),
        "net_gain": round(net, 2),
    }


def cmd_gain(gain, rate):
    result = calculate_tax(gain, rate)
    result["status"] = "ok"
    output_json(result)


def calculate_portfolio_tax(mgr, prices, rate=0.26):
    """Calcola P&L e tasse per tutto il portfolio. Funzione pura, testabile."""
    results = []
    total_market_value = 0
    total_cost_basis = 0
    total_unrealized_gain = 0
    total_tax_if_sold = 0

    # Equity
    for ticker, h in mgr.get_all_holdings().items():
        if ticker not in prices:
            results.append({
                "ticker": ticker,
                "units": h.units,
                "cost_basis": round(h.total_cost, 2),
                "current_price": None,
                "market_value": None,
                "unrealized_gain": None,
                "tax_if_sold": None,
                "net_gain": None,
                "note": "Prezzo non fornito",
            })
            continue

        current_price = prices[ticker]
        market_value = h.units * current_price
        unrealized_gain = market_value - h.total_cost
        tax = unrealized_gain * rate if unrealized_gain > 0 else 0
        net = unrealized_gain - tax

        total_market_value += market_value
        total_cost_basis += h.total_cost
        total_unrealized_gain += unrealized_gain
        total_tax_if_sold += tax

        results.append({
            "ticker": ticker,
            "units": h.units,
            "avg_price": round(h.avg_price, 4),
            "cost_basis": round(h.total_cost, 2),
            "current_price": current_price,
            "market_value": round(market_value, 2),
            "unrealized_gain": round(unrealized_gain, 2),
            "unrealized_pct": round((unrealized_gain / h.total_cost * 100) if h.total_cost > 0 else 0, 2),
            "tax_if_sold": round(tax, 2),
            "net_gain": round(net, 2),
        })

    # Gold
    gold = mgr.get_gold_holding()
    if gold.units > 0:
        gold_price = prices.get("GOLD", prices.get("GLD"))
        if gold_price:
            gold_mv = gold.units * gold_price
            gold_gain = gold_mv - gold.total_cost
            gold_tax = gold_gain * rate if gold_gain > 0 else 0
            total_market_value += gold_mv
            total_cost_basis += gold.total_cost
            total_unrealized_gain += gold_gain
            total_tax_if_sold += gold_tax

            results.append({
                "ticker": "GOLD",
                "units": gold.units,
                "avg_price": round(gold.avg_price, 4),
                "cost_basis": round(gold.total_cost, 2),
                "current_price": gold_price,
                "market_value": round(gold_mv, 2),
                "unrealized_gain": round(gold_gain, 2),
                "unrealized_pct": round((gold_gain / gold.total_cost * 100) if gold.total_cost > 0 else 0, 2),
                "tax_if_sold": round(gold_tax, 2),
                "net_gain": round(gold_gain - gold_tax, 2),
            })
        else:
            results.append({
                "ticker": "GOLD",
                "units": gold.units,
                "cost_basis": round(gold.total_cost, 2),
                "current_price": None,
                "note": "Prezzo oro non fornito (usa chiave GOLD o GLD)",
            })

    return {
        "tax_rate": rate,
        "positions": results,
        "totals": {
            "market_value": round(total_market_value, 2),
            "cost_basis": round(total_cost_basis, 2),
            "unrealized_gain": round(total_unrealized_gain, 2),
            "total_tax_if_sold": round(total_tax_if_sold, 2),
            "net_after_tax": round(total_unrealized_gain - total_tax_if_sold, 2),
        },
        "realized": {
            "total_realized_gains": round(mgr.total_realized_gains, 2),
            "total_taxes_paid": round(mgr.total_taxes_paid, 2),
        },
    }


def cmd_portfolio(prices, rate, state_file=None):
    sf = Path(state_file) if state_file else STATE_FILE
    if not sf.exists():
        output_error(f"File di stato non trovato: {sf}")

    from core.portfolio_manager import PortfolioManager
    mgr = PortfolioManager(sf)

    result = calculate_portfolio_tax(mgr, prices, rate)
    result["status"] = "ok"
    result["nota_minusvalenze"] = (
        "Art. 68 TUIR: le minusvalenze sono compensabili con plusvalenze "
        "della stessa categoria entro 4 anni dalla realizzazione."
    )
    output_json(result)


def main():
    parser = argparse.ArgumentParser(description="Tax Calculator CLI")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--gain", type=float, help="Capital gain lordo da tassare")
    group.add_argument("--portfolio", action="store_true",
                       help="Calcola P&L netto con tasse per tutto il portfolio")

    parser.add_argument("--rate", type=float, default=0.26,
                        help="Aliquota fiscale (default: 0.26 = 26%% IT)")
    parser.add_argument("--prices", type=str,
                        help='Prezzi attuali in EUR come JSON: \'{"NVDA":130,"GLD":55}\'')
    parser.add_argument("--state-file", type=str, default=None,
                        help="Path al file di stato (default: portfolio_state.json)")

    args = parser.parse_args()

    if args.gain is not None:
        cmd_gain(args.gain, args.rate)
    elif args.portfolio:
        if not args.prices:
            output_error("--prices richiesto con --portfolio")
        try:
            prices = json.loads(args.prices)
        except json.JSONDecodeError as e:
            output_error(f"JSON prezzi non valido: {e}")
        cmd_portfolio(prices, args.rate, state_file=args.state_file)


if __name__ == "__main__":
    main()
