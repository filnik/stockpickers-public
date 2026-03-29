#!/usr/bin/env python3
"""
Market Status — Stato mercato completo in formato strutturato.
Output JSON su stdout. Exit code 0=ok, 1=errore.

Uso:
  python3 scripts/market_status.py
  python3 scripts/market_status.py --section semaforo
  python3 scripts/market_status.py --section algo --scan-file test.json
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.data_fetcher import fetch_scan_data

SECTIONS = ["semaforo", "crash", "algo", "gold", "geopolitica", "trump", "outlook", "levels"]


def output_json(data, exit_code=0):
    print(json.dumps(data, indent=2, default=str))
    sys.exit(exit_code)


def output_error(msg):
    output_json({"error": msg}, exit_code=1)


def extract_semaforo(timing):
    """Estrae semaforo con risk layer e sizing factor."""
    verdict = timing.get("verdict", "GIALLO")
    crash = timing.get("crash_check", {})
    total_raw = crash.get("total", 0)
    # total puo' essere un numero o il verdetto (es. "ROSSO") — deriviamo il conteggio dagli indicatori
    if isinstance(total_raw, int):
        total_warnings = total_raw
    else:
        indicators = crash.get("indicators", [])
        total_warnings = sum(1 for i in indicators if i.get("color") in ("red", "yellow"))

    if total_warnings >= 4:
        risk_layer = "ALLARME"
        sizing_factor = 0.5
    elif total_warnings >= 3:
        risk_layer = "WARNING"
        sizing_factor = 0.75
    else:
        risk_layer = "NORMALE"
        sizing_factor = 1.0

    return {
        "verdict": verdict,
        "verdict_label": timing.get("verdict_label", ""),
        "summary": timing.get("summary", ""),
        "risk_layer": risk_layer,
        "sizing_factor": sizing_factor,
        "warning_count": total_warnings,
    }


def extract_crash_check(timing):
    """Estrae dettagli crash check."""
    crash = timing.get("crash_check", {})
    return {
        "total": crash.get("total", 0),
        "indicators": crash.get("indicators", []),
    }


def extract_algo_flows(timing):
    """Estrae flussi algoritmici."""
    algo = timing.get("algo_flows", {})
    return {
        "net_flow_billions": algo.get("net_flow_billions", 0),
        "direction": algo.get("direction", "NEUTRAL"),
        "cascade_risk": algo.get("cascade_risk", "UNKNOWN"),
        "signals": algo.get("signals", []),
    }


def extract_gold_check(timing):
    """Estrae stato oro."""
    gold = timing.get("gold_check", {})
    return {
        "price": gold.get("gold_price"),
        "fair_value": gold.get("fair_value"),
        "deviation_pct": gold.get("deviation_pct"),
        "status": gold.get("status", ""),
        "allocation_pct": gold.get("allocation_pct"),
        "should_sell": gold.get("should_sell", False),
        "action": gold.get("action", ""),
    }


def extract_geopolitica(timing):
    """Estrae situazione geopolitica."""
    geo = timing.get("geopolitica", {})
    return {
        "summary": geo.get("summary", ""),
        "conflicts": geo.get("conflicts", []),
    }


def extract_trump_cycles(timing):
    """Estrae cicli Trump con interpretazione fase."""
    cycles = timing.get("trump_cycles", [])
    result = []
    for cycle in cycles:
        step = cycle.get("step", 0)
        total = cycle.get("total_steps", 10)

        if step <= 3:
            phase_interpretation = "escalation"
        elif step <= 5:
            phase_interpretation = "peak_fear"
        elif step <= 8:
            phase_interpretation = "recovery"
        else:
            phase_interpretation = "resolution"

        result.append({
            **cycle,
            "phase_interpretation": phase_interpretation,
            "progress_pct": round(step / total * 100) if total > 0 else 0,
        })
    return result


def extract_outlook(scan_data):
    """Estrae outlook."""
    outlook = scan_data.get("outlook", {})
    return {
        "direction": outlook.get("direction", ""),
        "summary": outlook.get("summary", ""),
        "scenarios": outlook.get("scenarios", []),
        "action_items": outlook.get("action_items", []),
    }


def extract_levels(scan_data):
    """Estrae livelli da osservare."""
    return scan_data.get("levels_to_watch", [])


def build_full_status(scan_data):
    """Costruisce stato mercato completo."""
    timing = scan_data.get("timing", {})
    return {
        "semaforo": extract_semaforo(timing),
        "crash_check": extract_crash_check(timing),
        "algo_flows": extract_algo_flows(timing),
        "gold": extract_gold_check(timing),
        "geopolitica": extract_geopolitica(timing),
        "trump_cycles": extract_trump_cycles(timing),
        "outlook": extract_outlook(scan_data),
        "levels_to_watch": extract_levels(scan_data),
    }


def main():
    parser = argparse.ArgumentParser(description="Market Status CLI")
    parser.add_argument("--section", choices=SECTIONS,
                        help="Sezione specifica (default: tutte)")
    parser.add_argument("--scan-file", type=str,
                        help="File locale JSON (per test, bypassa fetch)")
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

    if args.section:
        timing = data.get("timing", {})
        section_map = {
            "semaforo": lambda: extract_semaforo(timing),
            "crash": lambda: extract_crash_check(timing),
            "algo": lambda: extract_algo_flows(timing),
            "gold": lambda: extract_gold_check(timing),
            "geopolitica": lambda: extract_geopolitica(timing),
            "trump": lambda: extract_trump_cycles(timing),
            "outlook": lambda: extract_outlook(data),
            "levels": lambda: extract_levels(data),
        }
        result = section_map[args.section]()
        output_json({
            "status": "ok",
            "section": args.section,
            "data": result,
            "freshness_warning": freshness_warning,
        })
    else:
        full = build_full_status(data)
        output_json({
            "status": "ok",
            **full,
            "freshness_warning": freshness_warning,
        })


if __name__ == "__main__":
    main()
