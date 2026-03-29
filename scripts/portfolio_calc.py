#!/usr/bin/env python3
"""
Portfolio Calculator — CLI wrapper per core/portfolio_manager.py.
Output JSON su stdout. Exit code 0=ok, 1=errore.

Uso:
  python3 scripts/portfolio_calc.py --status
  python3 scripts/portfolio_calc.py --buy TICKER UNITS PRICE_EUR
  python3 scripts/portfolio_calc.py --sell TICKER UNITS PRICE_EUR
  python3 scripts/portfolio_calc.py --buy-gold UNITS PRICE_EUR
  python3 scripts/portfolio_calc.py --sell-gold UNITS PRICE_EUR
  python3 scripts/portfolio_calc.py --history
  python3 scripts/portfolio_calc.py --validate
  python3 scripts/portfolio_calc.py --recalc
"""

import argparse
import json
import sys
from pathlib import Path

# Aggiungi root al path per import core/
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.portfolio_manager import PortfolioManager

STATE_FILE = ROOT / "portfolio_state.json"

KNOWN_TICKERS = {
    "NVDA": {"name": "NVIDIA Corporation", "isin": "US67066G1040"},
    "AVGO": {"name": "Broadcom Inc.", "isin": "US11135F1012"},
    "AMD": {"name": "Advanced Micro Devices", "isin": "US0079031078"},
    "MSFT": {"name": "Microsoft Corporation", "isin": "US5949181045"},
    "AAPL": {"name": "Apple Inc.", "isin": "US0378331005"},
    "GOOGL": {"name": "Alphabet Inc.", "isin": "US02079K3059"},
    "AMZN": {"name": "Amazon.com Inc.", "isin": "US0231351067"},
    "META": {"name": "Meta Platforms Inc.", "isin": "US30303M1027"},
    "TSLA": {"name": "Tesla Inc.", "isin": "US88160R1014"},
    "APH": {"name": "Amphenol Corporation", "isin": "US0320951017"},
    "LRCX": {"name": "Lam Research Corp.", "isin": "US5128071082"},
    "MU": {"name": "Micron Technology", "isin": "US5951121038"},
    "WDC": {"name": "Western Digital Corp.", "isin": "US9581021055"},
    "RDDT": {"name": "Reddit Inc.", "isin": "US75734B1008"},
    "HLNE": {"name": "Hamilton Lane Inc.", "isin": "US4073191005"},
    "GLD": {"name": "SPDR Gold Shares", "isin": "US78463V1070"},
    "PPFB.DE": {"name": "iShares Physical Gold ETC", "isin": "IE00B4ND3602"},
    "SAN.MC": {"name": "Banco Santander", "isin": "ES0113900J37"},
    "BBVA.MC": {"name": "BBVA", "isin": "ES0113211835"},
    "RHM.DE": {"name": "Rheinmetall AG", "isin": "DE0007030009"},
    "ENR.DE": {"name": "Siemens Energy AG", "isin": "DE000ENER6Y0"},
    "IG.MI": {"name": "Italgas SpA", "isin": "IT0005211237"},
}


def output_json(data, exit_code=0):
    print(json.dumps(data, indent=2, default=str))
    sys.exit(exit_code)


def output_error(msg):
    output_json({"error": msg}, exit_code=1)


def cmd_status(mgr):
    holdings = {}
    for ticker, h in mgr.get_all_holdings().items():
        holdings[ticker] = {
            "units": h.units,
            "avg_price_eur": round(h.avg_price, 4),
            "cost_basis": round(h.total_cost, 2),
        }

    gold = mgr.get_gold_holding()
    gold_info = {
        "units": gold.units,
        "avg_price_eur": round(gold.avg_price, 4) if gold.units > 0 else 0,
        "cost_basis": round(gold.total_cost, 2),
    }

    output_json({
        "status": "ok",
        "equity_holdings": holdings,
        "gold": gold_info,
        "total_invested": round(mgr.get_cash_invested(), 2),
        "total_cash_out": round(mgr.total_cash_out, 2),
        "total_realized_gains": round(mgr.total_realized_gains, 2),
        "total_taxes_paid": round(mgr.total_taxes_paid, 2),
        "net_cost_basis": round(mgr.net_cost_basis, 2),
        "last_update": mgr.get_last_update(),
        "tickers_metadata": mgr.get_tickers_dict(),
    })


def cmd_buy(mgr, ticker, units, price):
    ticker = ticker.upper()
    # Assicura metadata
    existing = mgr.get_tickers_dict()
    if ticker not in existing:
        meta = KNOWN_TICKERS.get(ticker, {"name": ticker})
        meta.setdefault("buy_type", "manual")
        mgr.set_ticker_metadata(ticker, meta)

    mgr.add_equity_transaction(ticker, units, price, "BUY")
    h = mgr.get_holding(ticker)
    output_json({
        "status": "ok",
        "action": "BUY",
        "ticker": ticker,
        "units_bought": units,
        "price_eur": price,
        "total_cost": round(units * price, 2),
        "position": {
            "units": h.units,
            "avg_price_eur": round(h.avg_price, 4),
            "cost_basis": round(h.total_cost, 2),
        },
    })


def cmd_sell(mgr, ticker, units, price):
    ticker = ticker.upper()
    h = mgr.get_holding(ticker)
    if h.units <= 0:
        output_error(f"{ticker} non in portafoglio (0 units)")
    if units > h.units + 0.001:
        output_error(f"Vendita {units} > possedute {h.units:.4f}")

    # Calcola gain
    cost_of_sold = (h.total_cost / h.units) * units if h.units > 0 else 0
    proceeds = units * price
    gain = proceeds - cost_of_sold

    taxes_paid = round(gain * 0.26, 2) if gain > 0 else 0
    mgr.add_equity_transaction(
        ticker, units, price, "SELL",
        gain_eur=gain if gain > 0 else None,
        taxes_paid=taxes_paid if taxes_paid > 0 else None,
    )
    remaining = mgr.get_holding(ticker)
    output_json({
        "status": "ok",
        "action": "SELL",
        "ticker": ticker,
        "units_sold": units,
        "price_eur": price,
        "proceeds": round(proceeds, 2),
        "gain_eur": round(gain, 2),
        "taxes_paid": round(taxes_paid, 2),
        "remaining": {
            "units": remaining.units,
            "cost_basis": round(remaining.total_cost, 2),
        },
    })


def cmd_buy_gold(mgr, units, price):
    mgr.add_gold_transaction(units, price, "BUY")
    h = mgr.get_gold_holding()
    output_json({
        "status": "ok",
        "action": "BUY_GOLD",
        "units_bought": units,
        "price_eur": price,
        "total_cost": round(units * price, 2),
        "position": {
            "units": h.units,
            "avg_price_eur": round(h.avg_price, 4),
            "cost_basis": round(h.total_cost, 2),
        },
    })


def cmd_sell_gold(mgr, units, price):
    h = mgr.get_gold_holding()
    if h.units <= 0:
        output_error("Nessuna posizione oro (0 units)")
    if units > h.units + 0.001:
        output_error(f"Vendita {units} > possedute {h.units:.4f}")

    cost_of_sold = (h.total_cost / h.units) * units if h.units > 0 else 0
    proceeds = units * price
    gain = proceeds - cost_of_sold

    taxes_paid = round(gain * 0.26, 2) if gain > 0 else 0
    mgr.add_gold_transaction(
        units, price, "SELL",
        gain_eur=gain if gain > 0 else None,
        taxes_paid=taxes_paid if taxes_paid > 0 else None,
    )
    remaining = mgr.get_gold_holding()
    output_json({
        "status": "ok",
        "action": "SELL_GOLD",
        "units_sold": units,
        "price_eur": price,
        "proceeds": round(proceeds, 2),
        "gain_eur": round(gain, 2),
        "taxes_paid": round(taxes_paid, 2),
        "remaining": {
            "units": remaining.units,
            "cost_basis": round(remaining.total_cost, 2),
        },
    })


def cmd_history(mgr):
    output_json({
        "status": "ok",
        "history": mgr.get_history(),
        "total_transactions": len(mgr.get_history()),
    })


def cmd_validate(mgr):
    errors = mgr.validate()
    output_json({
        "status": "ok" if not errors else "errors",
        "valid": len(errors) == 0,
        "errors": errors,
    })


def cmd_recalc(mgr):
    totals = mgr.recalculate_totals()
    mgr.save()
    output_json({
        "status": "ok",
        "recalculated": totals,
    })


def main():
    parser = argparse.ArgumentParser(description="Portfolio Calculator CLI")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--status", action="store_true", help="Mostra stato portfolio")
    group.add_argument("--buy", nargs=3, metavar=("TICKER", "UNITS", "PRICE_EUR"),
                       help="Registra acquisto equity")
    group.add_argument("--sell", nargs=3, metavar=("TICKER", "UNITS", "PRICE_EUR"),
                       help="Registra vendita equity")
    group.add_argument("--buy-gold", nargs=2, metavar=("UNITS", "PRICE_EUR"),
                       help="Registra acquisto oro")
    group.add_argument("--sell-gold", nargs=2, metavar=("UNITS", "PRICE_EUR"),
                       help="Registra vendita oro")
    group.add_argument("--history", action="store_true", help="Storico transazioni")
    group.add_argument("--validate", action="store_true", help="Verifica coerenza JSON")
    group.add_argument("--recalc", action="store_true", help="Ricalcola totali da history")

    parser.add_argument("--state-file", type=str, default=str(STATE_FILE),
                        help="Path al file di stato (default: portfolio_state.json)")

    args = parser.parse_args()
    state_path = Path(args.state_file)

    if not state_path.exists() and not args.buy and not args.buy_gold:
        output_error(f"File di stato non trovato: {state_path}")

    mgr = PortfolioManager(state_path)

    if args.status:
        cmd_status(mgr)
    elif args.buy:
        ticker, units, price = args.buy
        cmd_buy(mgr, ticker, float(units), float(price))
    elif args.sell:
        ticker, units, price = args.sell
        cmd_sell(mgr, ticker, float(units), float(price))
    elif args.buy_gold:
        units, price = args.buy_gold
        cmd_buy_gold(mgr, float(units), float(price))
    elif args.sell_gold:
        units, price = args.sell_gold
        cmd_sell_gold(mgr, float(units), float(price))
    elif args.history:
        cmd_history(mgr)
    elif args.validate:
        cmd_validate(mgr)
    elif args.recalc:
        cmd_recalc(mgr)


if __name__ == "__main__":
    main()
