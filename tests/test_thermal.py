"""Isı transferi ve optimum yalıtım hesaplama motoru birim testleri."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from yalitim_hesaplama.models import PipeParameters  # noqa: E402
from yalitim_hesaplama.thermal import (  # noqa: E402
    calculate_heat_transfer,
    critical_insulation_radius,
    optimize_double_layer,
    optimize_single_layer,
    total_resistance_double_layer,
    total_resistance_single_layer,
)


def sample_params(**overrides: object) -> PipeParameters:
    base = {
        "inner_diameter_mm": 100.0,
        "outer_diameter_mm": 114.3,
        "pipe_length_m": 50.0,
        "inner_temp_c": 150.0,
        "outer_temp_c": 20.0,
        "inner_convection_w_m2k": 1200.0,
        "outer_convection_w_m2k": 12.0,
        "pipe_conductivity_w_mk": 45.0,
        "layer1_conductivity_w_mk": 0.040,
        "layer1_unit_cost_per_m3": 3500.0,
        "energy_unit_price_per_kwh": 3.20,
        "annual_operating_hours": 6000.0,
        "project_lifetime_years": 5.0,
        "layer2_conductivity_w_mk": 0.036,
        "layer2_unit_cost_per_m3": 4600.0,
    }
    base.update(overrides)
    return PipeParameters(**base)


class TestThermalEngine(unittest.TestCase):
    def test_critical_insulation_radius(self) -> None:
        r_cr = critical_insulation_radius(0.04, 10.0)
        self.assertAlmostEqual(r_cr, 0.004, places=6)

    def test_single_and_double_layer_resistance_match_when_layer2_is_zero(self) -> None:
        r1 = total_resistance_single_layer(0.05, 0.057, 0.107, 1000.0, 12.0, 45.0, 0.04, 50.0)
        r2 = total_resistance_double_layer(0.05, 0.057, 0.107, 0.107, 1000.0, 12.0, 45.0, 0.04, 0.035, 50.0)
        self.assertAlmostEqual(r1, r2, places=10)

    def test_cold_pipe_heat_transfer_is_positive(self) -> None:
        q = calculate_heat_transfer(inner_temp_c=-10.0, outer_temp_c=25.0, total_resistance_k_w=0.5)
        self.assertAlmostEqual(q, 70.0, places=6)

    def test_optimize_single_layer_reduces_total_cost(self) -> None:
        params = sample_params()
        result = optimize_single_layer(params)

        self.assertGreater(result.layer1_thickness_m, 0.0)
        self.assertEqual(result.layer2_thickness_m, 0.0)
        self.assertLess(result.heat_transfer_w, result.bare_heat_transfer_w)
        self.assertLess(result.total_cost, result.bare_annual_energy_cost * params.project_lifetime_years)
        self.assertGreater(result.savings_percent, 50.0)
        self.assertIsNotNone(result.payback_years)
        self.assertGreater(result.payback_years or 0.0, 0.0)
        self.assertEqual(len(result.cost_curve), 301)

    def test_optimize_double_layer_is_at_least_as_good_as_single_layer(self) -> None:
        params = sample_params(
            layer1_conductivity_w_mk=0.050,
            layer1_unit_cost_per_m3=2500.0,
            layer2_conductivity_w_mk=0.028,
            layer2_unit_cost_per_m3=4500.0,
        )
        single = optimize_single_layer(params, max_thickness_mm=200)
        double = optimize_double_layer(params, max_layer_thickness_mm=200, step_mm=2)

        self.assertLessEqual(double.total_cost, single.total_cost + 1e-6)
        self.assertGreater(double.total_thickness_m, 0.0)

    def test_longer_lifetime_yields_thicker_or_equal_optimum_insulation(self) -> None:
        short_res = optimize_single_layer(sample_params(project_lifetime_years=1.0))
        long_res = optimize_single_layer(sample_params(project_lifetime_years=10.0))
        self.assertGreaterEqual(long_res.layer1_thickness_m, short_res.layer1_thickness_m)

    def test_zero_temp_difference_yields_zero_insulation(self) -> None:
        result = optimize_single_layer(sample_params(inner_temp_c=20.0, outer_temp_c=20.0))
        self.assertEqual(result.layer1_thickness_m, 0.0)
        self.assertEqual(result.heat_transfer_w, 0.0)
        self.assertEqual(result.total_cost, 0.0)

    def test_validation_rejects_invalid_diameters(self) -> None:
        with self.assertRaises(ValueError):
            optimize_single_layer(sample_params(inner_diameter_mm=120.0, outer_diameter_mm=100.0))

    def test_validation_rejects_invalid_hours(self) -> None:
        with self.assertRaises(ValueError):
            optimize_single_layer(sample_params(annual_operating_hours=9000.0))

    def test_validation_requires_second_layer_fields(self) -> None:
        with self.assertRaises(ValueError):
            optimize_double_layer(sample_params(layer2_conductivity_w_mk=None))


if __name__ == "__main__":
    unittest.main()
