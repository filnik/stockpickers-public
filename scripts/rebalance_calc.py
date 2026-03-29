#!/usr/bin/env python3
"""
Rebalance Calculator — Suggerimenti di ribilanciamento per profilo di rischio.
Output JSON su stdout. Exit code 0=ok, 1=errore.

Uso:
  python3 scripts/rebalance_calc.py --profile balanced --prices '{"NVDA":130,"GLD":55}'
  python3 scripts/rebalance_calc.py --profile aggressive --prices '{"NVDA":130}'
  python3 scripts/rebalance_calc.py --profile conservative --prices '{"NVDA":130,"GLD":55}' --budget 1000
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

STATE_FILE = ROOT / "portfolio_state.json"

# Target allocazione per profilo
PROFILES = {
    "conservative": {
        "gold_target": 0.20,  # 20% oro
        "equity_target": 0.70,  # 70% equity
        "cash_target": 0.10,  # 10% cash buffer
        "description": "Conservativo: stabilita', dividendi, protezione capitale",
    },
    "balanced": {
        "gold_target": 0.15,
        "equity_target": 0.80,
        "cash_target": 0.05,
        "description": "Bilanciato: mix crescita e sicurezza",
    },
    "aggressive": {
        "gold_target": 0.10,
        "equity_target": 0.90,
        "cash_target": 0.00,
        "description": "Aggressivo: massima crescita, accetta volatilita'",
    },
}


def output_json(data, exit_code=0):
    print(json.dumps(data, indent=2, default=str))
    sys.exit(exit_code)


def output_error(msg):
    output_json({"error": msg}, exit_code=1)


def calculate_rebalance(equity_value, gold_value, profile_name):
    """Calcola delta di ribilanciamento. Funzione pura, testabile.

    Args:
        equity_value: Valore corrente equity in EUR
        gold_value: Valore corrente gold in EUR
        profile_name: Nome profilo ('conservative', 'balanced', 'aggressive')

    Returns:
        dict con current_pcts, target_pcts, deltas, e total_value
    """
    profile = PROFILES[profile_name]
    total_value = equity_value + gold_value

    if total_value <= 0:
        return None

    current_equity_pct = equity_value / total_value
    current_gold_pct = gold_value / total_value

    target_equity_value = total_value * profile["equity_target"]
    target_gold_value = total_value * profile["gold_target"]

    equity_delta = target_equity_value - equity_value
    gold_delta = target_gold_value - gold_value

    return {
        "total_value": total_value,
        "current_pcts": {
            "equity": current_equity_pct,
            "gold": current_gold_pct,
        },
        "target_pcts": {
            "equity": profile["equity_target"],
            "gold": profile["gold_target"],
            "cash": profile["cash_target"],
        },
        "deltas": {
            "equity": equity_delta,
            "gold": gold_delta,
        },
    }


def suggest_actions(equity_delta, gold_delta, current_pcts, target_pcts):
    """Genera lista di azioni suggerite. Funzione pura, testabile."""
    actions = []

    if gold_delta > 50:
        actions.append({
            "action": "BUY_GOLD",
            "amount_eur": round(gold_delta, 2),
            "reason": f"Oro sotto target ({current_pcts['gold']*100:.1f}% vs {target_pcts['gold']*100:.0f}%)",
        })
    elif gold_delta < -50:
        actions.append({
            "action": "REDUCE_GOLD",
            "amount_eur": round(abs(gold_delta), 2),
            "reason": f"Oro sopra target ({current_pcts['gold']*100:.1f}% vs {target_pcts['gold']*100:.0f}%)",
        })

    if equity_delta > 50:
        actions.append({
            "action": "BUY_EQUITY",
            "amount_eur": round(equity_delta, 2),
            "reason": f"Equity sotto target ({current_pcts['equity']*100:.1f}% vs {target_pcts['equity']*100:.0f}%)",
        })
    elif equity_delta < -50:
        actions.append({
            "action": "REDUCE_EQUITY",
            "amount_eur": round(abs(equity_delta), 2),
            "reason": f"Equity sopra target ({current_pcts['equity']*100:.1f}% vs {target_pcts['equity']*100:.0f}%)",
        })

    if not actions:
        actions.append({
            "action": "HOLD",
            "reason": "Portfolio gia' bilanciato (entro tolleranza)",
        })

    return actions


def calculate_budget_allocation(budget, profile_name):
    """Calcola allocazione budget mensile per profilo. Funzione pura, testabile."""
    profile = PROFILES[profile_name]
    budget_gold = budget * profile["gold_target"]
    budget_equity = budget * profile["equity_target"]
    return {
        "monthly_budget": budget,
        "allocate_gold": round(budget_gold, 2),
        "allocate_equity": round(budget_equity, 2),
        "note": f"Dividi il budget {profile['gold_target']*100:.0f}% oro / {profile['equity_target']*100:.0f}% equity",
    }


def main():
    parser = argparse.ArgumentParser(description="Rebalance Calculator CLI")
    parser.add_argument("--profile", required=True, choices=list(PROFILES.keys()),
                        help="Profilo di rischio")
    parser.add_argument("--prices", required=True, type=str,
                        help='Prezzi attuali EUR: \'{"NVDA":130,"GLD":55}\'')
    parser.add_argument("--budget", type=float, default=0,
                        help="Budget mensile disponibile per ribilanciamento (EUR)")
    parser.add_argument("--state-file", type=str, default=str(STATE_FILE),
                        help="Path al file di stato")

    args = parser.parse_args()
    state_path = Path(args.state_file)

    if not state_path.exists():
        output_error(f"File di stato non trovato: {state_path}")

    try:
        prices = json.loads(args.prices)
    except json.JSONDecodeError as e:
        output_error(f"JSON prezzi non valido: {e}")

    from core.portfolio_manager import PortfolioManager
    mgr = PortfolioManager(state_path)

    # Calcola valori attuali
    equity_positions = []
    total_equity_value = 0
    for ticker, h in mgr.get_all_holdings().items():
        if ticker in prices:
            mv = h.units * prices[ticker]
            equity_positions.append({
                "ticker": ticker,
                "units": h.units,
                "current_price": prices[ticker],
                "market_value": round(mv, 2),
                "cost_basis": round(h.total_cost, 2),
                "pnl": round(mv - h.total_cost, 2),
                "pnl_pct": round((mv - h.total_cost) / h.total_cost * 100 if h.total_cost > 0 else 0, 2),
            })
            total_equity_value += mv
        else:
            equity_positions.append({
                "ticker": ticker,
                "units": h.units,
                "current_price": None,
                "market_value": None,
                "note": "Prezzo non fornito",
            })

    gold = mgr.get_gold_holding()
    gold_price = prices.get("GOLD", prices.get("GLD", 0))
    gold_value = gold.units * gold_price if gold.units > 0 and gold_price > 0 else 0

    # Usa funzioni pure
    rebalance = calculate_rebalance(total_equity_value, gold_value, args.profile)
    if rebalance is None:
        output_error("Valore portfolio = 0. Verifica prezzi e holdings.")

    actions = suggest_actions(
        rebalance["deltas"]["equity"],
        rebalance["deltas"]["gold"],
        rebalance["current_pcts"],
        rebalance["target_pcts"],
    )

    budget_suggestion = None
    if args.budget > 0:
        budget_suggestion = calculate_budget_allocation(args.budget, args.profile)

    profile = PROFILES[args.profile]
    output_json({
        "status": "ok",
        "profile": args.profile,
        "profile_description": profile["description"],
        "current_allocation": {
            "total_value": round(rebalance["total_value"], 2),
            "equity_value": round(total_equity_value, 2),
            "equity_pct": round(rebalance["current_pcts"]["equity"] * 100, 2),
            "gold_value": round(gold_value, 2),
            "gold_pct": round(rebalance["current_pcts"]["gold"] * 100, 2),
        },
        "target_allocation": {
            "equity_pct": rebalance["target_pcts"]["equity"] * 100,
            "gold_pct": rebalance["target_pcts"]["gold"] * 100,
            "cash_pct": rebalance["target_pcts"]["cash"] * 100,
        },
        "deltas": {
            "equity_delta_eur": round(rebalance["deltas"]["equity"], 2),
            "gold_delta_eur": round(rebalance["deltas"]["gold"], 2),
        },
        "positions": equity_positions,
        "gold": {
            "units": gold.units,
            "price": gold_price,
            "value": round(gold_value, 2),
            "cost_basis": round(gold.total_cost, 2),
        },
        "suggested_actions": actions,
        "budget_suggestion": budget_suggestion,
    })


if __name__ == "__main__":
    main()
