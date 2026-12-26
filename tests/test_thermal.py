"""Isı transferi, PWF, sıcaklık kısıtları, duyarlılık ve girdi doğrulama birim testleri."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from yalitim_hesaplama.materials import INSULATION_MATERIALS  # noqa: E402
from yalitim_hesaplama.models import PipeParameters  # noqa: E402
from yalitim_hesaplama.parsing import parse_user_number  # noqa: E402
from yalitim_hesaplama.thermal import (  # noqa: E402
    calculate_heat_transfer,
    critical_insulation_radius,
    nearest_commercial_thickness_mm,
    optimize_double_layer,
    optimize_single_layer,
    present_worth_factor,
    run_sensitivity_analysis,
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
        "discount_rate_percent": 0.0,
        "system_efficiency": 1.0,
        "layer2_conductivity_w_mk": 0.036,
        "layer2_unit_cost_per_m3": 4600.0,
    }
    base.update(overrides)
    return PipeParameters(**base)


class TestThermalEngine(unittest.TestCase):
    def test_critical_insulation_radius(self) -> None:
        r_cr = critical_insulation_radius(0.04, 10.0)
        self.assertAlmostEqual(r_cr, 0.004, places=6)

    def test_present_worth_factor(self) -> None:
        self.assertAlmostEqual(present_worth_factor(10.0, 0.0), 10.0, places=6)
        self.assertAlmostEqual(present_worth_factor(10.0, 10.0), 6.144567, places=5)

    def test_discount_rate_reduces_optimum_thickness(self) -> None:
        no_disc = optimize_single_layer(sample_params(project_lifetime_years=10.0, discount_rate_percent=0.0))
        with_disc = optimize_single_layer(sample_params(project_lifetime_years=10.0, discount_rate_percent=10.0))
        self.assertLess(with_disc.layer1_thickness_m, no_disc.layer1_thickness_m)
        self.assertEqual(round(no_disc.layer1_thickness_m * 1000), 254)
        self.assertEqual(round(with_disc.layer1_thickness_m * 1000), 210)

    def test_longer_lifetime_yields_thicker_or_equal_optimum_insulation(self) -> None:
        short_res = optimize_single_layer(sample_params(project_lifetime_years=1.0))
        long_res = optimize_single_layer(sample_params(project_lifetime_years=10.0))
        self.assertGreaterEqual(long_res.layer1_thickness_m, short_res.layer1_thickness_m)

    def test_zero_temp_difference_yields_zero_insulation(self) -> None:
        result = optimize_single_layer(sample_params(inner_temp_c=20.0, outer_temp_c=20.0))
        self.assertEqual(result.layer1_thickness_m, 0.0)
        self.assertEqual(result.heat_transfer_w, 0.0)
        self.assertEqual(result.total_cost, 0.0)

    def test_system_efficiency_increases_energy_cost(self) -> None:
        ideal = optimize_single_layer(sample_params(system_efficiency=1.0))
        boiler = optimize_single_layer(sample_params(system_efficiency=0.85))
        self.assertGreater(boiler.bare_annual_energy_cost, ideal.bare_annual_energy_cost)
        self.assertGreaterEqual(boiler.layer1_thickness_m, ideal.layer1_thickness_m)

    def test_system_efficiency_rejects_percentage_input(self) -> None:
        with self.assertRaises(ValueError):
            optimize_single_layer(sample_params(system_efficiency=85.0))

    def test_single_and_double_layer_resistance_match_when_layer2_is_zero(self) -> None:
        r1 = total_resistance_single_layer(0.05, 0.057, 0.107, 1000.0, 12.0, 45.0, 0.04, 50.0)
        r2 = total_resistance_double_layer(0.05, 0.057, 0.107, 0.107, 1000.0, 12.0, 45.0, 0.04, 0.035, 50.0)
        self.assertAlmostEqual(r1, r2, places=10)

    def test_cold_pipe_heat_transfer_and_warning(self) -> None:
        q = calculate_heat_transfer(inner_temp_c=-10.0, outer_temp_c=25.0, total_resistance_k_w=0.5)
        self.assertAlmostEqual(q, 70.0, places=6)
        res = optimize_single_layer(sample_params(inner_temp_c=5.0, outer_temp_c=25.0))
        self.assertTrue(any("yoğuşma" in w.lower() for w in res.warnings))

    def test_optimize_single_layer_reduces_total_cost(self) -> None:
        params = sample_params()
        result = optimize_single_layer(params)

        self.assertEqual(round(result.layer1_thickness_m * 1000), 194)
        self.assertEqual(result.layer2_thickness_m, 0.0)
        self.assertFalse(result.hit_upper_bound)
        self.assertLess(result.heat_transfer_w, result.bare_heat_transfer_w)
        self.assertGreater(result.savings_percent, 50.0)
        self.assertIsNotNone(result.payback_years)

    def test_upper_bound_warning_triggers(self) -> None:
        result = optimize_single_layer(sample_params(), max_thickness_mm=50)
        self.assertTrue(result.hit_upper_bound)
        self.assertTrue(any("üst sınırına" in w for w in result.warnings))

    def test_optimize_double_layer_is_at_least_as_good_as_single_layer(self) -> None:
        params = sample_params(
            layer1_conductivity_w_mk=0.050,
            layer1_unit_cost_per_m3=2500.0,
            layer2_conductivity_w_mk=0.028,
            layer2_unit_cost_per_m3=4500.0,
        )
        single = optimize_single_layer(params, max_thickness_mm=250)
        double = optimize_double_layer(params, max_layer_thickness_mm=250, step_mm=2)
        self.assertLessEqual(double.total_cost, single.total_cost + 1e-6)
        self.assertGreaterEqual(double.recommended_layer1_commercial_mm, 0)
        self.assertGreaterEqual(double.recommended_layer2_commercial_mm, 0)
        self.assertIn("1. Katman:", double.commercial_recommendation_text)
        self.assertIn("2. Katman:", double.commercial_recommendation_text)

    def test_double_layer_respects_interface_temperature_constraint(self) -> None:
        # 150 C boruda 1. katman Taş Yünü (650 C) + 2. katman ucuz/düşük k Kauçuk (105 C)
        params = sample_params(
            inner_temp_c=150.0,
            outer_temp_c=20.0,
            layer1_conductivity_w_mk=0.045,
            layer1_unit_cost_per_m3=4000.0,
            layer1_min_temp_c=-50.0,
            layer1_max_temp_c=650.0,
            layer2_conductivity_w_mk=0.030,
            layer2_unit_cost_per_m3=2500.0,
            layer2_min_temp_c=-50.0,
            layer2_max_temp_c=105.0,
        )
        res = optimize_double_layer(params, max_layer_thickness_mm=200, step_mm=2)
        self.assertGreater(res.layer1_thickness_m, 0.0)
        self.assertIsNotNone(res.interface_temp_c)
        if res.layer2_thickness_m > 0.0:
            self.assertLessEqual(res.interface_temp_c or 999.0, 105.0)

    def test_single_layer_rejects_material_exceeding_max_temp(self) -> None:
        params = sample_params(
            inner_temp_c=150.0,
            outer_temp_c=20.0,
            layer1_conductivity_w_mk=0.025,
            layer1_unit_cost_per_m3=5200.0,
            layer1_min_temp_c=-180.0,
            layer1_max_temp_c=110.0,
        )
        res = optimize_single_layer(params)
        self.assertEqual(res.layer1_thickness_m, 0.0)
        self.assertIn("Uygun değil", res.commercial_recommendation_text)
        self.assertNotIn("Yalıtım gerekmiyor", res.commercial_recommendation_text)
        self.assertTrue(any("sıcaklığına dayanmadığı" in w for w in res.warnings))

    def test_double_layer_commercial_rounding_respects_interface_temp_limit(self) -> None:
        # 250 C boruda 1. katman Tas Yunu (650 C) + 2. katman PUR (110 C)
        params = sample_params(
            inner_temp_c=250.0,
            outer_temp_c=20.0,
            discount_rate_percent=10.0,
            system_efficiency=0.85,
            layer1_conductivity_w_mk=0.040,
            layer1_unit_cost_per_m3=3500.0,
            layer1_min_temp_c=-50.0,
            layer1_max_temp_c=650.0,
            layer2_conductivity_w_mk=0.025,
            layer2_unit_cost_per_m3=5200.0,
            layer2_min_temp_c=-180.0,
            layer2_max_temp_c=110.0,
        )
        res = optimize_double_layer(params)
        r_in = params.inner_radius_m
        r_out = params.outer_radius_m
        r_l1 = r_out + res.recommended_layer1_commercial_mm / 1000.0
        r_l2 = r_l1 + res.recommended_layer2_commercial_mm / 1000.0
        two_pi_l = 2.0 * math.pi * params.pipe_length_m
        r_ic = 1.0 / (params.inner_convection_w_m2k * two_pi_l * r_in)
        r_pipe = math.log(r_out / r_in) / (two_pi_l * params.pipe_conductivity_w_mk)
        r_1 = math.log(r_l1 / r_out) / (two_pi_l * params.layer1_conductivity_w_mk) if r_l1 > r_out else 0.0
        r_2 = math.log(r_l2 / r_l1) / (two_pi_l * params.layer2_conductivity_w_mk) if r_l2 > r_l1 else 0.0
        r_oc = 1.0 / (params.outer_convection_w_m2k * two_pi_l * r_l2)
        t_interface_comm = params.inner_temp_c - (params.inner_temp_c - params.outer_temp_c) * (
            (r_ic + r_pipe + r_1) / (r_ic + r_pipe + r_1 + r_2 + r_oc)
        )
        if res.recommended_layer2_commercial_mm > 0:
            self.assertLessEqual(t_interface_comm, 110.0)

    def test_temp_safety_margin_keeps_interface_below_limit(self) -> None:
        params = sample_params(
            inner_temp_c=250.0,
            outer_temp_c=20.0,
            discount_rate_percent=10.0,
            system_efficiency=0.85,
            layer1_conductivity_w_mk=0.040,
            layer1_unit_cost_per_m3=3500.0,
            layer1_min_temp_c=-50.0,
            layer1_max_temp_c=650.0,
            layer2_conductivity_w_mk=0.025,
            layer2_unit_cost_per_m3=5200.0,
            layer2_min_temp_c=-180.0,
            layer2_max_temp_c=110.0,
            temp_safety_margin_c=10.0,
        )
        res = optimize_double_layer(params)
        if res.layer2_thickness_m > 0:
            self.assertLessEqual(res.interface_temp_c or 999.0, 100.0)
        with self.assertRaises(ValueError):
            optimize_single_layer(sample_params(temp_safety_margin_c=-5.0))

    def test_sensitivity_analysis_monotonic_thickness(self) -> None:
        rows = run_sensitivity_analysis(sample_params(discount_rate_percent=10.0))
        self.assertEqual(len(rows), 3)
        self.assertLessEqual(rows[0].optimum_total_mm, rows[1].optimum_total_mm)
        self.assertLessEqual(rows[1].optimum_total_mm, rows[2].optimum_total_mm)

    def test_nearest_commercial_thickness(self) -> None:
        mm, text = nearest_commercial_thickness_mm(194.0)
        self.assertEqual(mm, 200)
        self.assertIn("2 × 100 mm", text)

    def test_material_temperature_limit_warning(self) -> None:
        pur = next(m for m in INSULATION_MATERIALS if "PUR" in m.name)
        rockwool = next(m for m in INSULATION_MATERIALS if "Rockwool" in m.name)
        self.assertIsNotNone(pur.check_temperature_range(400.0, 20.0))
        self.assertIsNone(rockwool.check_temperature_range(150.0, 20.0))

    def test_validation_rejects_invalid_diameters(self) -> None:
        with self.assertRaises(ValueError):
            optimize_single_layer(sample_params(inner_diameter_mm=120.0, outer_diameter_mm=100.0))

    def test_validation_rejects_invalid_hours(self) -> None:
        with self.assertRaises(ValueError):
            optimize_single_layer(sample_params(annual_operating_hours=9000.0))

    def test_validation_requires_second_layer_fields(self) -> None:
        with self.assertRaises(ValueError):
            optimize_double_layer(sample_params(layer2_conductivity_w_mk=None))

    def test_validation_rejects_below_absolute_zero_and_nan(self) -> None:
        with self.assertRaises(ValueError):
            optimize_single_layer(sample_params(inner_temp_c=-500.0))
        with self.assertRaises(ValueError):
            optimize_single_layer(sample_params(inner_temp_c=math.nan))
        with self.assertRaises(ValueError):
            optimize_single_layer(sample_params(energy_unit_price_per_kwh=math.inf))

    def test_parse_user_number_guards_thousands_dot(self) -> None:
        self.assertAlmostEqual(parse_user_number("0.040", "k"), 0.04)
        self.assertAlmostEqual(parse_user_number("114.3", "D"), 114.3)
        self.assertAlmostEqual(parse_user_number("3,20", "fiyat"), 3.2)
        with self.assertRaises(ValueError):
            parse_user_number("1.200", "h")
        with self.assertRaises(ValueError):
            parse_user_number("3.500", "maliyet")
        with self.assertRaises(ValueError):
            parse_user_number("nan", "T")


if __name__ == "__main__":
    unittest.main()
