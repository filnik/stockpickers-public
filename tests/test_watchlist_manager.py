"""Test per scripts/watchlist_manager.py — funzioni pure + integration CLI."""

import json
import subprocess
import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.watchlist_manager import (
    load_watchlist, save_watchlist, add_item, remove_item, check_watchlist,
)

SCRIPT = str(Path(__file__).resolve().parent.parent / "scripts" / "watchlist_manager.py")


def run_cli(*args, watchlist_file=None):
    """Helper: invoca watchlist_manager.py e ritorna (exit_code, parsed_json)."""
    cmd = ["python3", SCRIPT]
    cmd.extend(args)
    if watchlist_file:
        cmd.extend(["--watchlist-file", str(watchlist_file)])
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        data = {"raw_stdout": result.stdout, "raw_stderr": result.stderr}
    return result.returncode, data


class TestLoadSave:
    def test_load_nonexistent(self, tmp_path):
        wl = load_watchlist(tmp_path / "nope.json")
        assert wl == {"items": []}

    def test_save_and_load(self, tmp_watchlist_file):
        data = {"items": [{"ticker": "NVDA", "added": "2026-03-23", "note": None,
                           "alert_below": None, "alert_above": None}]}
        save_watchlist(data, tmp_watchlist_file)
        loaded = load_watchlist(tmp_watchlist_file)
        assert len(loaded["items"]) == 1
        assert loaded["items"][0]["ticker"] == "NVDA"


class TestAddRemove:
    def test_add_item(self):
        wl = {"items": []}
        item = add_item(wl, "NVDA", note="Aspetto dip")
        assert item["ticker"] == "NVDA"
        assert item["note"] == "Aspetto dip"
        assert len(wl["items"]) == 1

    def test_add_uppercase(self):
        wl = {"items": []}
        item = add_item(wl, "nvda")
        assert item["ticker"] == "NVDA"

    def test_add_with_alerts(self):
        wl = {"items": []}
        item = add_item(wl, "NVDA", alert_below=100.0, alert_above=200.0)
        assert item["alert_below"] == 100.0
        assert item["alert_above"] == 200.0

    def test_add_duplicate_raises(self):
        wl = {"items": []}
        add_item(wl, "NVDA")
        with pytest.raises(ValueError, match="gia' presente"):
            add_item(wl, "NVDA")

    def test_remove_item(self):
        wl = {"items": [{"ticker": "NVDA", "added": "2026-03-23",
                         "note": None, "alert_below": None, "alert_above": None}]}
        remove_item(wl, "NVDA")
        assert len(wl["items"]) == 0

    def test_remove_nonexistent_raises(self):
        wl = {"items": []}
        with pytest.raises(ValueError, match="non trovato"):
            remove_item(wl, "AAPL")


class TestCheckWatchlist:
    def test_check_found_in_scanner(self, sample_scan_data):
        wl = {"items": [
            {"ticker": "MSFT", "added": "2026-03-23", "note": None,
             "alert_below": None, "alert_above": None},
        ]}
        results = check_watchlist(wl, sample_scan_data)
        assert len(results) == 1
        r = results[0]
        assert r["found_in_scanner"] is True
        assert "quality" in r["scanner_sources"]
        assert r["price"] == 420.0

    def test_check_not_found(self, sample_scan_data):
        wl = {"items": [
            {"ticker": "XYZ", "added": "2026-03-23", "note": None,
             "alert_below": None, "alert_above": None},
        ]}
        results = check_watchlist(wl, sample_scan_data)
        assert results[0]["found_in_scanner"] is False
        assert results[0]["scanner_sources"] == []

    def test_alert_below_triggered(self, sample_scan_data):
        wl = {"items": [
            {"ticker": "MSFT", "added": "2026-03-23", "note": None,
             "alert_below": 500.0, "alert_above": None},
        ]}
        results = check_watchlist(wl, sample_scan_data)
        assert len(results[0]["alerts_triggered"]) == 1
        assert "alert" in results[0]["alerts_triggered"][0].lower()

    def test_alert_above_triggered(self, sample_scan_data):
        wl = {"items": [
            {"ticker": "MSFT", "added": "2026-03-23", "note": None,
             "alert_below": None, "alert_above": 400.0},
        ]}
        results = check_watchlist(wl, sample_scan_data)
        assert len(results[0]["alerts_triggered"]) == 1

    def test_alert_not_triggered(self, sample_scan_data):
        wl = {"items": [
            {"ticker": "MSFT", "added": "2026-03-23", "note": None,
             "alert_below": 100.0, "alert_above": 900.0},
        ]}
        results = check_watchlist(wl, sample_scan_data)
        assert len(results[0]["alerts_triggered"]) == 0


class TestCli:
    def test_list_empty(self, tmp_watchlist_file):
        code, data = run_cli("--list", watchlist_file=tmp_watchlist_file)
        assert code == 0
        assert data["total"] == 0
        assert data["items"] == []

    def test_add_and_list(self, tmp_watchlist_file):
        code, data = run_cli("--add", "NVDA", "--note", "test",
                             watchlist_file=tmp_watchlist_file)
        assert code == 0
        assert data["action"] == "ADD"
        assert data["item"]["ticker"] == "NVDA"

        code, data = run_cli("--list", watchlist_file=tmp_watchlist_file)
        assert code == 0
        assert data["total"] == 1

    def test_add_duplicate(self, tmp_watchlist_file):
        run_cli("--add", "NVDA", watchlist_file=tmp_watchlist_file)
        code, data = run_cli("--add", "NVDA", watchlist_file=tmp_watchlist_file)
        assert code == 1
        assert "error" in data

    def test_remove(self, tmp_watchlist_file):
        run_cli("--add", "NVDA", watchlist_file=tmp_watchlist_file)
        code, data = run_cli("--remove", "NVDA", watchlist_file=tmp_watchlist_file)
        assert code == 0
        assert data["action"] == "REMOVE"

    def test_remove_nonexistent(self, tmp_watchlist_file):
        code, data = run_cli("--remove", "XYZ", watchlist_file=tmp_watchlist_file)
        assert code == 1
        assert "error" in data

    def test_check_with_scan_file(self, tmp_watchlist_file, scan_file):
        run_cli("--add", "MSFT", watchlist_file=tmp_watchlist_file)
        code, data = run_cli("--check", "--scan-file", str(scan_file),
                             watchlist_file=tmp_watchlist_file)
        assert code == 0
        assert data["total"] == 1
        assert data["results"][0]["found_in_scanner"] is True

    def test_check_without_scan_file(self, tmp_watchlist_file):
        code, data = run_cli("--check", watchlist_file=tmp_watchlist_file)
        assert code == 1
        assert "error" in data

    def test_add_with_alerts(self, tmp_watchlist_file):
        code, data = run_cli("--add", "NVDA", "--alert-below", "100",
                             "--alert-above", "200",
                             watchlist_file=tmp_watchlist_file)
        assert code == 0
        assert data["item"]["alert_below"] == 100.0
        assert data["item"]["alert_above"] == 200.0
