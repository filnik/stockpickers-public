"""
Scanner Utils — Normalizzazione e filtri condivisi per stock_advisor e market_scanner.

Gestisce la differenza di schema tra top_picks (campi al top level)
e scanner lists (campi in analysis{} con nomi diversi).
"""

RATING_ORDER = {"STRONG BUY": 3, "BUY": 2, "HOLD": 1}

# Mappatura campi top_picks -> schema unificato
_TOP_PICKS_MAP = {
    "pe": ("fundamentals", "pe"),
    "fwd_pe": ("fundamentals", "fwd_pe"),
    "rev_growth": ("fundamentals", "rev_growth"),
    "margins": ("fundamentals", "margins"),
    "roe": ("fundamentals", "roe"),
}


def normalize_candidate(stock, source_list):
    """Normalizza uno stock da qualsiasi lista in schema unificato.

    Schema output:
        ticker, name, source, rating, description, pro, con,
        trailing_pe, forward_pe, revenue_growth, profit_margins, roe,
        clenow, defensive_ok, wyckoff_phase, wyckoff_phase_score,
        sector, industry, market_cap, price, link,
        earnings_quality, current_ratio, debt_equity, fcf_yield,
        next_earnings, drop_pct, expected_growth, upside_pct, rsi,
        peg, roic
    """
    if source_list == "top_picks":
        fundamentals = stock.get("fundamentals") or {}
        return {
            "ticker": stock.get("ticker", ""),
            "name": stock.get("name", ""),
            "source": "top_picks",
            "rating": stock.get("rating", ""),
            "description": stock.get("description", ""),
            "pro": stock.get("pro", []),
            "con": stock.get("con", []),
            "trailing_pe": fundamentals.get("pe"),
            "forward_pe": fundamentals.get("fwd_pe"),
            "revenue_growth": fundamentals.get("rev_growth"),
            "profit_margins": fundamentals.get("margins"),
            "roe": fundamentals.get("roe"),
            "clenow": stock.get("clenow"),
            "defensive_ok": stock.get("defensive_ok"),
            "wyckoff_phase": stock.get("wyckoff_phase"),
            "wyckoff_phase_score": stock.get("wyckoff_phase_score"),
            "sector": stock.get("sector", ""),
            "industry": stock.get("industry", ""),
            "market_cap": stock.get("market_cap"),
            "price": stock.get("price"),
            "link": stock.get("link"),
            "earnings_quality": stock.get("earnings_quality"),
            "current_ratio": stock.get("current_ratio"),
            "debt_equity": stock.get("debt_equity"),
            "fcf_yield": stock.get("fcf_yield"),
            "next_earnings": stock.get("next_earnings"),
            "algo_direction": stock.get("algo_direction"),
            "algo_details": stock.get("algo_details"),
            # Campi scanner-specifici
            "drop_pct": stock.get("drop_pct"),
            "expected_growth": stock.get("expected_growth"),
            "upside_pct": stock.get("upside_pct"),
            "rsi": stock.get("rsi"),
            "peg": stock.get("peg"),
            "roic": stock.get("roic"),
        }
    else:
        analysis = stock.get("analysis") or {}
        return {
            "ticker": stock.get("ticker", ""),
            "name": stock.get("name", ""),
            "source": source_list,
            "rating": analysis.get("rating", ""),
            "description": analysis.get("description", ""),
            "pro": analysis.get("pro", []),
            "con": analysis.get("con", []),
            "trailing_pe": stock.get("trailing_pe"),
            "forward_pe": stock.get("forward_pe"),
            "revenue_growth": stock.get("revenue_growth"),
            "profit_margins": stock.get("profit_margins"),
            "roe": stock.get("roe"),
            "clenow": stock.get("clenow"),
            "defensive_ok": stock.get("defensive_ok"),
            "wyckoff_phase": stock.get("wyckoff_phase"),
            "wyckoff_phase_score": stock.get("wyckoff_phase_score"),
            "sector": stock.get("sector", ""),
            "industry": stock.get("industry", ""),
            "market_cap": stock.get("market_cap"),
            "price": stock.get("price"),
            "link": stock.get("link"),
            "earnings_quality": stock.get("earnings_quality"),
            "current_ratio": stock.get("current_ratio"),
            "debt_equity": stock.get("debt_equity"),
            "fcf_yield": stock.get("fcf_yield"),
            "next_earnings": stock.get("next_earnings"),
            "algo_direction": stock.get("algo_direction"),
            "algo_details": stock.get("algo_details"),
            # Campi scanner-specifici
            "drop_pct": stock.get("drop_pct"),
            "expected_growth": stock.get("expected_growth"),
            "upside_pct": stock.get("upside_pct"),
            "rsi": stock.get("rsi"),
            "peg": stock.get("peg"),
            "roic": stock.get("roic"),
        }


def filter_by_sector(stocks, sector):
    """Filtra per settore (case-insensitive partial match)."""
    sector_lower = sector.lower()
    return [s for s in stocks if sector_lower in (s.get("sector") or "").lower()]


def filter_by_clenow_min(stocks, min_clenow):
    """Filtra per Clenow score minimo."""
    return [s for s in stocks if (s.get("clenow") or 0) >= min_clenow]


def filter_by_defensive(stocks):
    """Filtra solo defensive_ok=true."""
    return [s for s in stocks if s.get("defensive_ok") is True]


def filter_by_wyckoff_accumulation(stocks):
    """Filtra solo fase Accumulation."""
    return [s for s in stocks if "accumulation" in (s.get("wyckoff_phase") or "").lower()]


def sort_stocks(stocks, key, reverse=True):
    """Ordina stocks per chiave. Valori None vanno in fondo."""
    def sort_key(s):
        val = s.get(key)
        if key == "rating":
            return RATING_ORDER.get(val, 0)
        if val is None:
            return float("-inf") if reverse else float("inf")
        return val
    return sorted(stocks, key=sort_key, reverse=reverse)
