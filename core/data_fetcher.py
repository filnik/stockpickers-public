"""
Data Fetcher — Fetch centralizzato di full_scan.json con cache.

Modulo riutilizzabile per tutti gli script che necessitano dei dati StockPickers.
Cache locale con TTL 5 min, atomic writes, freshness check.
"""

import json
import os
import tempfile
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_URL = "https://stockpickers.app/full_scan.json"
CACHE_DIR = Path.home() / ".cache" / "stockpickers"
CACHE_FILE = CACHE_DIR / "scan_cache.json"
CACHE_TTL = 300  # 5 minuti
FRESHNESS_THRESHOLD_HOURS = 48

EXPECTED_KEYS = ["timing", "outlook", "top_picks", "dips", "quality", "growth", "fallen", "retracement"]


def check_freshness(generated_str, threshold_hours=FRESHNESS_THRESHOLD_HOURS):
    """Controlla se i dati sono freschi. Ritorna warning string o None."""
    if not generated_str:
        return "Campo 'generated' mancante, impossibile verificare freshness"
    try:
        gen_dt = datetime.fromisoformat(generated_str.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        hours_old = (now - gen_dt).total_seconds() / 3600
        if hours_old >= threshold_hours:
            return f"Dati vecchi di {hours_old:.0f}h (soglia: {threshold_hours}h)"
    except (ValueError, TypeError):
        return f"Formato 'generated' non valido: {generated_str}"
    return None


def validate_scan_structure(data):
    """Verifica che le chiavi attese siano presenti. Ritorna lista di chiavi mancanti."""
    if not isinstance(data, dict):
        return EXPECTED_KEYS[:]
    return [k for k in EXPECTED_KEYS if k not in data]


def _read_cache(path, ttl):
    """Legge la cache se valida. Ritorna dict o None."""
    try:
        if not path.exists():
            return None
        raw = path.read_text(encoding="utf-8")
        wrapper = json.loads(raw)
        fetched_at = wrapper.get("fetched_at", 0)
        if time.time() - fetched_at > ttl:
            return None
        return wrapper.get("data")
    except (json.JSONDecodeError, KeyError, TypeError):
        # Cache corrotta: cancella
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
        return None


def _write_cache(data, path):
    """Scrive la cache con atomic write."""
    path.parent.mkdir(parents=True, exist_ok=True)
    wrapper = {"fetched_at": time.time(), "data": data}
    try:
        fd, tmp_path = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(wrapper, f)
            os.replace(tmp_path, str(path))
        except Exception:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
            raise
    except OSError:
        pass  # Cache write failure non-fatal


def _fetch_from_url(url, timeout=15):
    """Fetch da URL. Ritorna dict. Lancia su errore."""
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "StockPickers-Advisor/1.0"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
    return json.loads(raw)


def fetch_scan_data(url=DEFAULT_URL, cache_file=None, cache_ttl=CACHE_TTL,
                    force_refresh=False, scan_file=None):
    """Fetch full_scan.json con cache.

    Args:
        url: URL da cui scaricare i dati
        cache_file: Path della cache (default: ~/.cache/stockpickers/scan_cache.json)
        cache_ttl: TTL cache in secondi
        force_refresh: Ignora cache
        scan_file: File locale da usare al posto dell'URL (per test)

    Returns:
        (data_dict, warning_or_none)
    """
    if cache_file is None:
        cache_file = CACHE_FILE

    # File locale per test
    if scan_file:
        path = Path(scan_file)
        if not path.exists():
            raise FileNotFoundError(f"Scan file non trovato: {scan_file}")
        data = json.loads(path.read_text(encoding="utf-8"))
        warning = check_freshness(data.get("generated"))
        return data, warning

    # Cache check
    if not force_refresh:
        cached = _read_cache(Path(cache_file), cache_ttl)
        if cached is not None:
            warning = check_freshness(cached.get("generated"))
            return cached, warning

    # Fetch da URL
    data = _fetch_from_url(url)
    _write_cache(data, Path(cache_file))
    warning = check_freshness(data.get("generated"))
    return data, warning
