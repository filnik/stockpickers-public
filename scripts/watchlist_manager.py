#!/usr/bin/env python3
"""
Watchlist Manager — Gestione watchlist personale con cross-reference scanner.
Output JSON su stdout. Exit code 0=ok, 1=errore.

Uso:
  python3 scripts/watchlist_manager.py --list
  python3 scripts/watchlist_manager.py --add TICKER [--note "..."] [--alert-below N] [--alert-above N]
  python3 scripts/watchlist_manager.py --remove TICKER
  python3 scripts/watchlist_manager.py --check --scan-file PATH
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.scanner_utils import normalize_candidate

DEFAULT_WATCHLIST = ROOT / "watchlist.json"

SCANNER_LISTS = ["top_picks", "dips", "quality", "growth", "fallen", "retracement"]


def output_json(data, exit_code=0):
    print(json.dumps(data, indent=2, default=str))
    sys.exit(exit_code)


def output_error(msg):
    output_json({"error": msg}, exit_code=1)


# --- Funzioni pure (testabili) ---

def load_watchlist(path):
    """Carica la watchlist da file. Ritorna dict con 'items' list."""
    p = Path(path)
    if not p.exists():
        return {"items": []}
    try:
        with open(p, "r") as f:
            data = json.load(f)
        if "items" not in data:
            data["items"] = []
        return data
    except (json.JSONDecodeError, IOError):
        return {"items": []}


def save_watchlist(data, path):
    """Salva la watchlist su file."""
    with open(path, "w") as f:
        json.dump(data, f, indent=2, default=str)


def add_item(watchlist, ticker, note=None, alert_below=None, alert_above=None):
    """Aggiunge un ticker alla watchlist. Errore se gia' presente."""
    ticker = ticker.upper()
    existing = [i["ticker"] for i in watchlist["items"]]
    if ticker in existing:
        raise ValueError(f"{ticker} gia' presente nella watchlist")

    item = {
        "ticker": ticker,
        "added": datetime.now().strftime("%Y-%m-%d"),
        "note": note,
        "alert_below": alert_below,
        "alert_above": alert_above,
    }
    watchlist["items"].append(item)
    return item


def remove_item(watchlist, ticker):
    """Rimuove un ticker dalla watchlist. Errore se non presente."""
    ticker = ticker.upper()
    original_len = len(watchlist["items"])
    watchlist["items"] = [i for i in watchlist["items"] if i["ticker"] != ticker]
    if len(watchlist["items"]) == original_len:
        raise ValueError(f"{ticker} non trovato nella watchlist")


def check_watchlist(watchlist, scan_data):
    """Cross-reference watchlist con scanner data. Arricchisce ogni item."""
    results = []

    # Indicizza tutti i ticker dallo scan per lookup rapido
    ticker_index = {}
    for list_name in SCANNER_LISTS:
        for stock in scan_data.get(list_name, []):
            t = stock.get("ticker", "")
            if t:
                if t not in ticker_index:
                    ticker_index[t] = []
                ticker_index[t].append({
                    "source": list_name,
                    "data": normalize_candidate(stock, list_name),
                })

    for item in watchlist["items"]:
        ticker = item["ticker"]
        enriched = {
            "ticker": ticker,
            "added": item.get("added"),
            "note": item.get("note"),
            "alert_below": item.get("alert_below"),
            "alert_above": item.get("alert_above"),
            "found_in_scanner": False,
            "scanner_sources": [],
            "alerts_triggered": [],
        }

        matches = ticker_index.get(ticker, [])
        if matches:
            enriched["found_in_scanner"] = True
            enriched["scanner_sources"] = [m["source"] for m in matches]

            # Usa il primo match per dati base
            best = matches[0]["data"]
            enriched["price"] = best.get("price")
            enriched["rating"] = best.get("rating")
            enriched["clenow"] = best.get("clenow")
            enriched["sector"] = best.get("sector")
            enriched["drop_pct"] = best.get("drop_pct")

            # Check alert triggers
            price = best.get("price")
            if price is not None:
                if item.get("alert_below") is not None and price <= item["alert_below"]:
                    enriched["alerts_triggered"].append(
                        f"Prezzo ${price} <= alert ${item['alert_below']}"
                    )
                if item.get("alert_above") is not None and price >= item["alert_above"]:
                    enriched["alerts_triggered"].append(
                        f"Prezzo ${price} >= alert ${item['alert_above']}"
                    )

        results.append(enriched)

    return results


# --- CLI ---

def main():
    parser = argparse.ArgumentParser(description="Watchlist Manager CLI")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true", help="Mostra watchlist")
    group.add_argument("--add", type=str, metavar="TICKER", help="Aggiungi ticker")
    group.add_argument("--remove", type=str, metavar="TICKER", help="Rimuovi ticker")
    group.add_argument("--check", action="store_true",
                       help="Cross-reference con scanner data")

    parser.add_argument("--note", type=str, default=None, help="Nota per --add")
    parser.add_argument("--alert-below", type=float, default=None,
                        help="Alert se prezzo scende sotto questo valore")
    parser.add_argument("--alert-above", type=float, default=None,
                        help="Alert se prezzo sale sopra questo valore")
    parser.add_argument("--scan-file", type=str, default=None,
                        help="Path al file full_scan.json (richiesto per --check)")
    parser.add_argument("--watchlist-file", type=str, default=str(DEFAULT_WATCHLIST),
                        help="Path al file watchlist (default: watchlist.json)")

    args = parser.parse_args()
    wl_path = Path(args.watchlist_file)

    if args.list:
        wl = load_watchlist(wl_path)
        output_json({
            "status": "ok",
            "items": wl["items"],
            "total": len(wl["items"]),
        })

    elif args.add:
        wl = load_watchlist(wl_path)
        try:
            item = add_item(wl, args.add, note=args.note,
                           alert_below=args.alert_below, alert_above=args.alert_above)
        except ValueError as e:
            output_error(str(e))
        save_watchlist(wl, wl_path)
        output_json({
            "status": "ok",
            "action": "ADD",
            "item": item,
            "total": len(wl["items"]),
        })

    elif args.remove:
        wl = load_watchlist(wl_path)
        try:
            remove_item(wl, args.remove)
        except ValueError as e:
            output_error(str(e))
        save_watchlist(wl, wl_path)
        output_json({
            "status": "ok",
            "action": "REMOVE",
            "ticker": args.remove.upper(),
            "total": len(wl["items"]),
        })

    elif args.check:
        if not args.scan_file:
            output_error("--scan-file richiesto con --check")
        scan_path = Path(args.scan_file)
        if not scan_path.exists():
            output_error(f"File scan non trovato: {scan_path}")
        try:
            with open(scan_path, "r") as f:
                scan_data = json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            output_error(f"Errore lettura scan file: {e}")

        wl = load_watchlist(wl_path)
        results = check_watchlist(wl, scan_data)
        alerts = [r for r in results if r.get("alerts_triggered")]
        output_json({
            "status": "ok",
            "results": results,
            "total": len(results),
            "alerts_count": len(alerts),
        })


if __name__ == "__main__":
    main()
