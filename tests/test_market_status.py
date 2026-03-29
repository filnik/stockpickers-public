"""Test per scripts/market_status.py"""

import json
import subprocess
import sys
import pytest
from tests.conftest import _make_timing

from scripts.market_status import (
    extract_semaforo,
    extract_crash_check,
    extract_algo_flows,
    extract_gold_check,
    extract_geopolitica,
    extract_trump_cycles,
    extract_outlook,
    build_full_status,
)


class TestExtractSemaforo:
    def test_verde(self):
        timing = _make_timing(verdict="VERDE", crash_check={"total": 1, "indicators": []})
        result = extract_semaforo(timing)
        assert result["verdict"] == "VERDE"
        assert result["risk_layer"] == "NORMALE"
        assert result["sizing_factor"] == 1.0

    def test_giallo_warning(self):
        timing = _make_timing(verdict="GIALLO", crash_check={"total": 3, "indicators": []})
        result = extract_semaforo(timing)
        assert result["risk_layer"] == "WARNING"
        assert result["sizing_factor"] == 0.75

    def test_rosso_allarme(self):
        timing = _make_timing(verdict="ROSSO", crash_check={"total": 5, "indicators": []})
        result = extract_semaforo(timing)
        assert result["risk_layer"] == "ALLARME"
        assert result["sizing_factor"] == 0.5

    def test_boundary_2_is_normale(self):
        timing = _make_timing(crash_check={"total": 2, "indicators": []})
        result = extract_semaforo(timing)
        assert result["risk_layer"] == "NORMALE"

    def test_boundary_3_is_warning(self):
        timing = _make_timing(crash_check={"total": 3, "indicators": []})
        result = extract_semaforo(timing)
        assert result["risk_layer"] == "WARNING"

    def test_boundary_4_is_allarme(self):
        timing = _make_timing(crash_check={"total": 4, "indicators": []})
        result = extract_semaforo(timing)
        assert result["risk_layer"] == "ALLARME"


class TestExtractAlgoFlows:
    def test_buy_direction(self):
        timing = _make_timing()
        result = extract_algo_flows(timing)
        assert result["direction"] == "BUY"
        assert result["net_flow_billions"] == 2.5
        assert len(result["signals"]) == 2

    def test_sell_direction(self):
        timing = _make_timing(algo_flows={
            "net_flow_billions": -3.0, "direction": "SELL",
            "cascade_risk": "HIGH", "signals": []
        })
        result = extract_algo_flows(timing)
        assert result["direction"] == "SELL"
        assert result["cascade_risk"] == "HIGH"

    def test_empty_timing(self):
        result = extract_algo_flows({})
        assert result["direction"] == "NEUTRAL"
        assert result["net_flow_billions"] == 0


class TestExtractGoldCheck:
    def test_normal(self):
        timing = _make_timing()
        result = extract_gold_check(timing)
        assert result["price"] == 2900
        assert result["fair_value"] == 2600
        assert result["should_sell"] is False

    def test_should_sell(self):
        timing = _make_timing(gold_check={
            "gold_price": 4500, "fair_value": 2600, "deviation_pct": 73.0,
            "status": "OVERVALUED", "allocation_pct": 0, "should_sell": True, "action": "Vendi"
        })
        result = extract_gold_check(timing)
        assert result["should_sell"] is True
        assert result["allocation_pct"] == 0


class TestExtractTrumpCycles:
    def test_escalation_phase(self):
        timing = _make_timing(trump_cycles=[
            {"name": "Test", "type": "trade", "step": 2, "total_steps": 10,
             "next_step": "Escalate", "timing": "1w", "impact": "HIGH",
             "steps_detail": [], "predictions": []}
        ])
        result = extract_trump_cycles(timing)
        assert len(result) == 1
        assert result[0]["phase_interpretation"] == "escalation"
        assert result[0]["progress_pct"] == 20

    def test_peak_fear_phase(self):
        timing = _make_timing(trump_cycles=[
            {"name": "Test", "type": "trade", "step": 4, "total_steps": 10,
             "next_step": "Peak", "timing": "1w", "impact": "HIGH",
             "steps_detail": [], "predictions": []}
        ])
        result = extract_trump_cycles(timing)
        assert result[0]["phase_interpretation"] == "peak_fear"

    def test_recovery_phase(self):
        timing = _make_timing(trump_cycles=[
            {"name": "Test", "type": "trade", "step": 7, "total_steps": 10,
             "next_step": "Deal", "timing": "2w", "impact": "MEDIUM",
             "steps_detail": [], "predictions": []}
        ])
        result = extract_trump_cycles(timing)
        assert result[0]["phase_interpretation"] == "recovery"

    def test_resolution_phase(self):
        timing = _make_timing(trump_cycles=[
            {"name": "Test", "type": "trade", "step": 9, "total_steps": 10,
             "next_step": "Done", "timing": "1w", "impact": "LOW",
             "steps_detail": [], "predictions": []}
        ])
        result = extract_trump_cycles(timing)
        assert result[0]["phase_interpretation"] == "resolution"

    def test_empty_cycles(self):
        timing = _make_timing(trump_cycles=[])
        result = extract_trump_cycles(timing)
        assert result == []


class TestExtractGeopolitica:
    def test_with_conflicts(self):
        timing = _make_timing()
        result = extract_geopolitica(timing)
        assert len(result["conflicts"]) == 1
        assert "Ukraine" in result["conflicts"][0]["name"]


class TestBuildFullStatus:
    def test_full_status(self, sample_scan_data):
        result = build_full_status(sample_scan_data)
        assert "semaforo" in result
        assert "crash_check" in result
        assert "algo_flows" in result
        assert "gold" in result
        assert "geopolitica" in result
        assert "trump_cycles" in result
        assert "outlook" in result
        assert "levels_to_watch" in result


class TestCLI:
    def _run(self, *args):
        cmd = [sys.executable, "scripts/market_status.py"] + list(args)
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return result.returncode, json.loads(result.stdout) if result.stdout else {}

    def test_full_status_with_scan_file(self, scan_file):
        rc, data = self._run("--scan-file", str(scan_file))
        assert rc == 0
        assert data["status"] == "ok"
        assert "semaforo" in data
        assert "algo_flows" in data

    def test_single_section(self, scan_file):
        rc, data = self._run("--section", "semaforo", "--scan-file", str(scan_file))
        assert rc == 0
        assert data["status"] == "ok"
        assert data["section"] == "semaforo"
        assert "data" in data

    def test_algo_section(self, scan_file):
        rc, data = self._run("--section", "algo", "--scan-file", str(scan_file))
        assert rc == 0
        assert data["data"]["direction"] == "BUY"
