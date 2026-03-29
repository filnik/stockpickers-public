"""Test per core/data_fetcher.py"""

import json
import time
import pytest
from pathlib import Path
from datetime import datetime, timezone, timedelta

from core.data_fetcher import (
    check_freshness,
    validate_scan_structure,
    _read_cache,
    _write_cache,
    fetch_scan_data,
    EXPECTED_KEYS,
)


class TestCheckFreshness:
    def test_fresh_data_returns_none(self):
        now = datetime.now(timezone.utc).isoformat()
        assert check_freshness(now) is None

    def test_stale_data_returns_warning(self):
        old = (datetime.now(timezone.utc) - timedelta(hours=72)).isoformat()
        result = check_freshness(old)
        assert result is not None
        assert "72" in result

    def test_just_under_threshold(self):
        almost = (datetime.now(timezone.utc) - timedelta(hours=47, minutes=59)).isoformat()
        assert check_freshness(almost) is None

    def test_exactly_at_threshold(self):
        exact = (datetime.now(timezone.utc) - timedelta(hours=48)).isoformat()
        result = check_freshness(exact)
        assert result is not None

    def test_just_over_threshold(self):
        over = (datetime.now(timezone.utc) - timedelta(hours=48, minutes=1)).isoformat()
        result = check_freshness(over)
        assert result is not None

    def test_missing_generated(self):
        result = check_freshness(None)
        assert result is not None
        assert "mancante" in result

    def test_invalid_format(self):
        result = check_freshness("not-a-date")
        assert result is not None
        assert "non valido" in result

    def test_z_suffix(self):
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        assert check_freshness(now) is None


class TestCacheIO:
    def test_write_then_read(self, tmp_path):
        path = tmp_path / "cache.json"
        data = {"timing": {}, "generated": "2026-03-22T10:00:00Z"}
        _write_cache(data, path)
        result = _read_cache(path, ttl=300)
        assert result == data

    def test_expired_returns_none(self, tmp_path):
        path = tmp_path / "cache.json"
        data = {"test": True}
        _write_cache(data, path)
        # Modifica fetched_at per renderla scaduta
        wrapper = json.loads(path.read_text())
        wrapper["fetched_at"] = time.time() - 600
        path.write_text(json.dumps(wrapper))
        assert _read_cache(path, ttl=300) is None

    def test_missing_file_returns_none(self, tmp_path):
        path = tmp_path / "nonexistent.json"
        assert _read_cache(path, ttl=300) is None

    def test_corrupt_cache_deleted(self, tmp_path):
        path = tmp_path / "cache.json"
        path.write_text("not valid json{{{")
        result = _read_cache(path, ttl=300)
        assert result is None
        assert not path.exists()

    def test_atomic_write_creates_dirs(self, tmp_path):
        path = tmp_path / "sub" / "dir" / "cache.json"
        _write_cache({"test": True}, path)
        assert path.exists()


class TestFetchScanData:
    def test_with_scan_file(self, scan_file):
        data, warning = fetch_scan_data(scan_file=str(scan_file))
        assert "timing" in data
        assert "top_picks" in data
        assert warning is None

    def test_cache_hit(self, tmp_path, scan_file):
        cache_path = tmp_path / "cache.json"
        # Prima call: popola cache
        data1, _ = fetch_scan_data(scan_file=str(scan_file))
        _write_cache(data1, cache_path)
        # Seconda call: legge da cache
        data2, _ = fetch_scan_data(cache_file=str(cache_path))
        assert data2 == data1

    def test_force_refresh_ignores_cache(self, tmp_path, scan_file):
        cache_path = tmp_path / "cache.json"
        _write_cache({"old": True, "generated": "2020-01-01T00:00:00Z"}, cache_path)
        # force_refresh con scan_file bypassa cache
        data, _ = fetch_scan_data(scan_file=str(scan_file), force_refresh=True)
        assert "timing" in data

    def test_missing_scan_file(self):
        with pytest.raises(FileNotFoundError):
            fetch_scan_data(scan_file="/tmp/nonexistent_scan.json")


class TestValidateScanStructure:
    def test_all_keys_present(self, sample_scan_data):
        missing = validate_scan_structure(sample_scan_data)
        assert missing == []

    def test_missing_keys(self):
        data = {"timing": {}, "top_picks": []}
        missing = validate_scan_structure(data)
        assert "outlook" in missing
        assert "dips" in missing

    def test_not_a_dict(self):
        missing = validate_scan_structure("not a dict")
        assert missing == EXPECTED_KEYS
