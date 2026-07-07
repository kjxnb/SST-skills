"""Mock adapter for deterministic workflow validation outputs."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from adapters.base_adapter import BaseSimulationAdapter


RESULT_COLUMNS = [
	"time_s",
	"v_out_v",
	"i_out_a",
	"v_bus_v",
	"i_switch_peak_a",
	"p_in_w",
	"p_out_w",
	"temperature_c",
	"protection_triggered",
]


class MockSstAdapter(BaseSimulationAdapter):
	"""Deterministic mock adapter for workflow validation only."""

	def generate_result(self, case_row: dict[str, Any], project_meta: dict[str, Any]) -> pd.DataFrame:
		sample_rate_hz = float(project_meta["sample_rate_hz"])
		duration_s = float(project_meta["duration_s"])
		target_vout_v = float(project_meta["target_vout_v"])

		sample_count = max(int(sample_rate_hz * duration_s), 10)
		time_s = np.linspace(0.0, duration_s, sample_count, endpoint=False)

		vin_v = float(case_row["vin_v"])
		load_kw = float(case_row["load_kw"])
		switching_freq_hz = float(case_row["switching_freq_hz"])
		phase_shift_deg = float(case_row["phase_shift_deg"])
		dead_time_ns = float(case_row["dead_time_ns"])
		leakage_inductance_uh = float(case_row["leakage_inductance_uh"])

		load_ratio = load_kw / 150.0
		freq_penalty = max(0.0, (30000.0 - switching_freq_hz) / 20000.0)
		phase_penalty = max(0.0, (phase_shift_deg - 20.0) / 40.0)
		dead_time_penalty = abs(dead_time_ns - 150.0) / 350.0

		ripple_pct = 0.012 + 0.02 * freq_penalty + 0.02 * load_ratio
		overshoot_pct = 0.01 + 0.03 * phase_penalty + 0.015 * dead_time_penalty
		steady_error_pct = 0.003 + 0.02 * dead_time_penalty
		efficiency = 0.982 - 0.012 * load_ratio - 0.01 * freq_penalty - 0.012 * dead_time_penalty

		i_out_a = np.full(sample_count, load_kw * 1000.0 / target_vout_v)
		ripple_amplitude_v = target_vout_v * ripple_pct / 2.0
		steady_state_target_v = target_vout_v * (1.0 - steady_error_pct)
		transient = target_vout_v * overshoot_pct * np.exp(-time_s / max(duration_s / 8.0, 1e-4))
		ripple = ripple_amplitude_v * np.sin(2.0 * np.pi * switching_freq_hz * time_s)
		v_out_v = steady_state_target_v + transient + ripple

		i_switch_peak_base = i_out_a * (1.35 + phase_shift_deg / 70.0) + leakage_inductance_uh * 0.6
		i_switch_peak_a = i_switch_peak_base + 6.0 * np.exp(-time_s / max(duration_s / 6.0, 1e-4))

		temperature_c = 48.0 + load_kw * 0.24 + 18.0 * freq_penalty + 20.0 * phase_penalty
		temperature_c = temperature_c + 5.0 * (1.0 - np.exp(-time_s / max(duration_s / 5.0, 1e-4)))

		protection_triggered = (i_switch_peak_a > 300.0) | (temperature_c > 100.0)
		v_bus_v = np.full(sample_count, vin_v * 1.05)
		p_out_w = v_out_v * i_out_a
		p_in_w = p_out_w / max(efficiency, 0.85)

		return pd.DataFrame(
			{
				"time_s": time_s,
				"v_out_v": v_out_v,
				"i_out_a": i_out_a,
				"v_bus_v": v_bus_v,
				"i_switch_peak_a": i_switch_peak_a,
				"p_in_w": p_in_w,
				"p_out_w": p_out_w,
				"temperature_c": temperature_c,
				"protection_triggered": protection_triggered,
			},
			columns=RESULT_COLUMNS,
		)
