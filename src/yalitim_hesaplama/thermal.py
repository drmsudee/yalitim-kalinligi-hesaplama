"""Silindirik boru sistemleri için ısı transferi ve optimum yalıtım motoru."""

from __future__ import annotations

import math
from dataclasses import replace

from .models import CostPoint, OptimizationResult, PipeParameters, SensitivityRow

STANDARD_COMMERCIAL_MM: tuple[int, ...] = (
    0,
    20,
    25,
    30,
    40,
    50,
    60,
    70,
    80,
    90,
    100,
    120,
    140,
    150,
    160,
    180,
    200,
    220,
    240,
    250,
    260,
    280,
    300,
    320,
    350,
    360,
    400,
    450,
    500,
)


def present_worth_factor(lifetime_years: float, discount_rate_percent: float = 0.0) -> float:
    """N yıllık proje ömrü ve reel iskonto oranı (%) için Bugünkü Değer Faktörünü (PWF) hesaplar."""
    if lifetime_years <= 0:
        raise ValueError("Proje ömrü sıfırdan büyük olmalıdır.")
    if discount_rate_percent < 0:
        raise ValueError("Reel iskonto oranı negatif olamaz.")
    if discount_rate_percent == 0.0:
        return lifetime_years
    r = discount_rate_percent / 100.0
    return (1.0 - (1.0 + r) ** (-lifetime_years)) / r


def nearest_commercial_thickness_mm(thickness_mm: float) -> tuple[int, str]:
    """Teorik optimum kalınlığa en yakın ticari boru yalıtım kalınlığını ve katman önerisini döndürür."""
    if thickness_mm <= 0.0:
        return 0, "0 mm (Yalıtım gerekmiyor)"

    nearest = min(STANDARD_COMMERCIAL_MM[1:], key=lambda std: abs(std - thickness_mm))
    if nearest <= 100:
        return nearest, f"{nearest} mm (tek katman standart)"

    # 100 mm üzeri ticari kalınlıklarda pratik çok katmanlı kombinasyon önerisi
    if nearest % 100 == 0:
        layers = nearest // 100
        return nearest, f"{nearest} mm ({layers} × 100 mm)"
    if nearest % 80 == 0:
        layers = nearest // 80
        return nearest, f"{nearest} mm ({layers} × 80 mm)"
    if nearest % 50 == 0:
        layers = nearest // 50
        return nearest, f"{nearest} mm ({layers} × 50 mm)"

    first = 100
    rem = nearest - first
    return nearest, f"{nearest} mm ({first} + {rem} mm)"


def critical_insulation_radius(insulation_conductivity_w_mk: float, outer_convection_w_m2k: float) -> float:
    """Silindirik boru için kritik yalıtım yarıçapını (m) hesaplar: r_cr = k / h_o."""
    if insulation_conductivity_w_mk <= 0 or outer_convection_w_m2k <= 0:
        raise ValueError("Isı iletkenliği ve dış taşınım katsayısı sıfırdan büyük olmalıdır.")
    return insulation_conductivity_w_mk / outer_convection_w_m2k


def total_resistance_single_layer(
    inner_radius_m: float,
    outer_radius_m: float,
    insulation_outer_radius_m: float,
    inner_convection_w_m2k: float,
    outer_convection_w_m2k: float,
    pipe_conductivity_w_mk: float,
    layer1_conductivity_w_mk: float,
    pipe_length_m: float,
) -> float:
    """Tek katmanlı silindirik boru sisteminin toplam ısıl direncini (K/W) hesaplar."""
    two_pi_l = 2.0 * math.pi * pipe_length_m
    r_inner_conv = 1.0 / (inner_convection_w_m2k * two_pi_l * inner_radius_m)
    r_pipe_cond = math.log(outer_radius_m / inner_radius_m) / (two_pi_l * pipe_conductivity_w_mk)
    r_ins_cond = (
        math.log(insulation_outer_radius_m / outer_radius_m) / (two_pi_l * layer1_conductivity_w_mk)
        if insulation_outer_radius_m > outer_radius_m
        else 0.0
    )
    r_outer_conv = 1.0 / (outer_convection_w_m2k * two_pi_l * insulation_outer_radius_m)
    return r_inner_conv + r_pipe_cond + r_ins_cond + r_outer_conv


def total_resistance_double_layer(
    inner_radius_m: float,
    outer_radius_m: float,
    layer1_outer_radius_m: float,
    layer2_outer_radius_m: float,
    inner_convection_w_m2k: float,
    outer_convection_w_m2k: float,
    pipe_conductivity_w_mk: float,
    layer1_conductivity_w_mk: float,
    layer2_conductivity_w_mk: float,
    pipe_length_m: float,
) -> float:
    """İki katmanlı silindirik boru sisteminin toplam ısıl direncini (K/W) hesaplar."""
    two_pi_l = 2.0 * math.pi * pipe_length_m
    r_inner_conv = 1.0 / (inner_convection_w_m2k * two_pi_l * inner_radius_m)
    r_pipe_cond = math.log(outer_radius_m / inner_radius_m) / (two_pi_l * pipe_conductivity_w_mk)
    r_layer1_cond = (
        math.log(layer1_outer_radius_m / outer_radius_m) / (two_pi_l * layer1_conductivity_w_mk)
        if layer1_outer_radius_m > outer_radius_m
        else 0.0
    )
    r_layer2_cond = (
        math.log(layer2_outer_radius_m / layer1_outer_radius_m) / (two_pi_l * layer2_conductivity_w_mk)
        if layer2_outer_radius_m > layer1_outer_radius_m
        else 0.0
    )
    r_outer_conv = 1.0 / (outer_convection_w_m2k * two_pi_l * layer2_outer_radius_m)
    return r_inner_conv + r_pipe_cond + r_layer1_cond + r_layer2_cond + r_outer_conv


def calculate_heat_transfer(inner_temp_c: float, outer_temp_c: float, total_resistance_k_w: float) -> float:
    """Sıcak veya soğuk boru için ısı transfer hızının büyüklüğünü (W) hesaplar."""
    return abs(inner_temp_c - outer_temp_c) / total_resistance_k_w


def annual_energy_cost(
    heat_transfer_w: float,
    annual_hours: float,
    energy_unit_price: float,
    system_efficiency: float = 1.0,
) -> float:
    """Kazan verimi veya soğutma COP'sini dikkate alarak yıllık enerji maliyetini hesaplar."""
    effective_power_w = heat_transfer_w / system_efficiency
    return (effective_power_w * annual_hours / 1000.0) * energy_unit_price


def single_layer_investment_cost(
    outer_radius_m: float,
    insulation_outer_radius_m: float,
    pipe_length_m: float,
    layer1_unit_cost: float,
) -> float:
    """Tek katmanlı yalıtımın hacimsel yatırım maliyetini hesaplar."""
    volume_m3 = math.pi * (insulation_outer_radius_m**2 - outer_radius_m**2) * pipe_length_m
    return volume_m3 * layer1_unit_cost


def double_layer_investment_cost(
    outer_radius_m: float,
    layer1_outer_radius_m: float,
    layer2_outer_radius_m: float,
    pipe_length_m: float,
    layer1_unit_cost: float,
    layer2_unit_cost: float,
) -> float:
    """İki katmanlı yalıtımın hacimsel yatırım maliyetini hesaplar."""
    vol1 = math.pi * (layer1_outer_radius_m**2 - outer_radius_m**2) * pipe_length_m
    vol2 = math.pi * (layer2_outer_radius_m**2 - layer1_outer_radius_m**2) * pipe_length_m
    return vol1 * layer1_unit_cost + vol2 * layer2_unit_cost


def optimize_single_layer(
    params: PipeParameters,
    max_thickness_mm: int = 500,
    step_mm: int = 1,
) -> OptimizationResult:
    """Tek katmanlı yalıtımda toplam ömür boyu maliyeti (NPV) minimize eden kalınlığı bulur."""
    params.validate(require_second_layer=False)

    r_in = params.inner_radius_m
    r_out = params.outer_radius_m
    pwf = present_worth_factor(params.project_lifetime_years, params.discount_rate_percent)

    bare_res = total_resistance_single_layer(
        r_in,
        r_out,
        r_out,
        params.inner_convection_w_m2k,
        params.outer_convection_w_m2k,
        params.pipe_conductivity_w_mk,
        params.layer1_conductivity_w_mk,
        params.pipe_length_m,
    )
    bare_q = calculate_heat_transfer(params.inner_temp_c, params.outer_temp_c, bare_res)
    bare_annual_cost = annual_energy_cost(
        bare_q, params.annual_operating_hours, params.energy_unit_price_per_kwh, params.system_efficiency
    )

    best_total = math.inf
    best_mm = 0
    best_q = bare_q
    best_annual = bare_annual_cost
    best_lifetime_energy = bare_annual_cost * pwf
    best_inv = 0.0
    curve: list[CostPoint] = []

    for thickness_mm in range(0, max_thickness_mm + 1, step_mm):
        thickness_m = thickness_mm / 1000.0
        ins_outer_r = r_out + thickness_m

        resistance = total_resistance_single_layer(
            r_in,
            r_out,
            ins_outer_r,
            params.inner_convection_w_m2k,
            params.outer_convection_w_m2k,
            params.pipe_conductivity_w_mk,
            params.layer1_conductivity_w_mk,
            params.pipe_length_m,
        )
        q_w = calculate_heat_transfer(params.inner_temp_c, params.outer_temp_c, resistance)
        annual_cost = annual_energy_cost(
            q_w, params.annual_operating_hours, params.energy_unit_price_per_kwh, params.system_efficiency
        )
        lifetime_energy = annual_cost * pwf
        inv_cost = single_layer_investment_cost(
            r_out, ins_outer_r, params.pipe_length_m, params.layer1_unit_cost_per_m3
        )
        total = lifetime_energy + inv_cost

        curve.append(
            CostPoint(
                thickness_mm=float(thickness_mm),
                energy_cost=lifetime_energy,
                investment_cost=inv_cost,
                total_cost=total,
            )
        )

        if total < best_total:
            best_total = total
            best_mm = thickness_mm
            best_q = q_w
            best_annual = annual_cost
            best_lifetime_energy = lifetime_energy
            best_inv = inv_cost

    hit_upper = best_mm >= max_thickness_mm
    warnings: list[str] = []
    if hit_upper:
        warnings.append(
            f"Optimum kalınlık arama üst sınırına ({max_thickness_mm} mm) dayandı; gerçek optimum daha kalın olabilir."
        )
    if params.inner_temp_c < params.outer_temp_c:
        warnings.append(
            "Soğuk hat tespit edildi: Bu model yalnızca ekonomik optimizasyon yapar; "
            "yoğuşma kontrolü ayrıca yapılmalıdır."
        )

    comm_mm, comm_text = nearest_commercial_thickness_mm(float(best_mm))

    return OptimizationResult(
        layer1_thickness_m=best_mm / 1000.0,
        layer2_thickness_m=0.0,
        heat_transfer_w=best_q,
        bare_heat_transfer_w=bare_q,
        annual_energy_cost=best_annual,
        bare_annual_energy_cost=bare_annual_cost,
        lifetime_energy_cost=best_lifetime_energy,
        investment_cost=best_inv,
        total_cost=best_total,
        critical_radius_m=critical_insulation_radius(
            params.layer1_conductivity_w_mk, params.outer_convection_w_m2k
        ),
        project_lifetime_years=params.project_lifetime_years,
        pwf=pwf,
        recommended_commercial_mm=comm_mm,
        commercial_recommendation_text=comm_text,
        hit_upper_bound=hit_upper,
        warnings=warnings,
        cost_curve=curve,
    )


def optimize_double_layer(
    params: PipeParameters,
    max_layer_thickness_mm: int = 250,
    step_mm: int = 2,
) -> OptimizationResult:
    """İki katmanlı yalıtımda toplam ömür boyu maliyeti (NPV) minimize eden kalınlık çiftini bulur."""
    params.validate(require_second_layer=True)
    assert params.layer2_conductivity_w_mk is not None
    assert params.layer2_unit_cost_per_m3 is not None

    r_in = params.inner_radius_m
    r_out = params.outer_radius_m
    k1 = params.layer1_conductivity_w_mk
    k2 = params.layer2_conductivity_w_mk
    c1 = params.layer1_unit_cost_per_m3
    c2 = params.layer2_unit_cost_per_m3
    pwf = present_worth_factor(params.project_lifetime_years, params.discount_rate_percent)

    bare_res = total_resistance_single_layer(
        r_in,
        r_out,
        r_out,
        params.inner_convection_w_m2k,
        params.outer_convection_w_m2k,
        params.pipe_conductivity_w_mk,
        k1,
        params.pipe_length_m,
    )
    bare_q = calculate_heat_transfer(params.inner_temp_c, params.outer_temp_c, bare_res)
    bare_annual_cost = annual_energy_cost(
        bare_q, params.annual_operating_hours, params.energy_unit_price_per_kwh, params.system_efficiency
    )

    best_total = math.inf
    best_t1_mm = 0
    best_t2_mm = 0
    best_q = bare_q
    best_annual = bare_annual_cost
    best_lifetime_energy = bare_annual_cost * pwf
    best_inv = 0.0

    envelope: dict[int, CostPoint] = {}

    for t1_mm in range(0, max_layer_thickness_mm + 1, step_mm):
        r_l1 = r_out + t1_mm / 1000.0
        for t2_mm in range(0, max_layer_thickness_mm + 1, step_mm):
            r_l2 = r_l1 + t2_mm / 1000.0

            resistance = total_resistance_double_layer(
                r_in,
                r_out,
                r_l1,
                r_l2,
                params.inner_convection_w_m2k,
                params.outer_convection_w_m2k,
                params.pipe_conductivity_w_mk,
                k1,
                k2,
                params.pipe_length_m,
            )
            q_w = calculate_heat_transfer(params.inner_temp_c, params.outer_temp_c, resistance)
            annual_cost = annual_energy_cost(
                q_w, params.annual_operating_hours, params.energy_unit_price_per_kwh, params.system_efficiency
            )
            lifetime_energy = annual_cost * pwf
            inv_cost = double_layer_investment_cost(r_out, r_l1, r_l2, params.pipe_length_m, c1, c2)
            total = lifetime_energy + inv_cost

            total_mm = t1_mm + t2_mm
            existing = envelope.get(total_mm)
            if existing is None or total < existing.total_cost:
                envelope[total_mm] = CostPoint(
                    thickness_mm=float(total_mm),
                    energy_cost=lifetime_energy,
                    investment_cost=inv_cost,
                    total_cost=total,
                )

            if total < best_total:
                best_total = total
                best_t1_mm = t1_mm
                best_t2_mm = t2_mm
                best_q = q_w
                best_annual = annual_cost
                best_lifetime_energy = lifetime_energy
                best_inv = inv_cost

    if step_mm > 1:
        t1_min = max(0, best_t1_mm - step_mm)
        t1_max = min(max_layer_thickness_mm, best_t1_mm + step_mm)
        t2_min = max(0, best_t2_mm - step_mm)
        t2_max = min(max_layer_thickness_mm, best_t2_mm + step_mm)

        for t1_mm in range(t1_min, t1_max + 1):
            r_l1 = r_out + t1_mm / 1000.0
            for t2_mm in range(t2_min, t2_max + 1):
                r_l2 = r_l1 + t2_mm / 1000.0
                resistance = total_resistance_double_layer(
                    r_in,
                    r_out,
                    r_l1,
                    r_l2,
                    params.inner_convection_w_m2k,
                    params.outer_convection_w_m2k,
                    params.pipe_conductivity_w_mk,
                    k1,
                    k2,
                    params.pipe_length_m,
                )
                q_w = calculate_heat_transfer(params.inner_temp_c, params.outer_temp_c, resistance)
                annual_cost = annual_energy_cost(
                    q_w, params.annual_operating_hours, params.energy_unit_price_per_kwh, params.system_efficiency
                )
                lifetime_energy = annual_cost * pwf
                inv_cost = double_layer_investment_cost(r_out, r_l1, r_l2, params.pipe_length_m, c1, c2)
                total = lifetime_energy + inv_cost
                if total < best_total:
                    best_total = total
                    best_t1_mm = t1_mm
                    best_t2_mm = t2_mm
                    best_q = q_w
                    best_annual = annual_cost
                    best_lifetime_energy = lifetime_energy
                    best_inv = inv_cost

    hit_upper = best_t1_mm >= max_layer_thickness_mm or best_t2_mm >= max_layer_thickness_mm
    warnings: list[str] = []
    if hit_upper:
        warnings.append(
            f"Katman kalınlığı arama üst sınırına ({max_layer_thickness_mm} mm) dayandı; "
            "gerçek optimum daha kalın olabilir."
        )
    if params.inner_temp_c < params.outer_temp_c:
        warnings.append(
            "Soğuk hat tespit edildi: Bu model yalnızca ekonomik optimizasyon yapar; "
            "yoğuşma kontrolü ayrıca yapılmalıdır."
        )

    curve = [envelope[k] for k in sorted(envelope.keys())]
    outer_k = k2 if best_t2_mm > 0 else k1
    comm_mm, comm_text = nearest_commercial_thickness_mm(float(best_t1_mm + best_t2_mm))

    return OptimizationResult(
        layer1_thickness_m=best_t1_mm / 1000.0,
        layer2_thickness_m=best_t2_mm / 1000.0,
        heat_transfer_w=best_q,
        bare_heat_transfer_w=bare_q,
        annual_energy_cost=best_annual,
        bare_annual_energy_cost=bare_annual_cost,
        lifetime_energy_cost=best_lifetime_energy,
        investment_cost=best_inv,
        total_cost=best_total,
        critical_radius_m=critical_insulation_radius(outer_k, params.outer_convection_w_m2k),
        project_lifetime_years=params.project_lifetime_years,
        pwf=pwf,
        recommended_commercial_mm=comm_mm,
        commercial_recommendation_text=comm_text,
        hit_upper_bound=hit_upper,
        warnings=warnings,
        cost_curve=curve,
    )


def run_sensitivity_analysis(
    params: PipeParameters,
    double_layer: bool = False,
    scenarios: tuple[tuple[str, float], ...] = (
        ("Enerji -%20", 0.8),
        ("Baz Senaryo", 1.0),
        ("Enerji +%20", 1.2),
    ),
) -> list[SensitivityRow]:
    """Enerji birim fiyatındaki değişimlere göre optimum kalınlık duyarlılık analizini hesaplar."""
    rows: list[SensitivityRow] = []
    for label, mult in scenarios:
        scaled_price = params.energy_unit_price_per_kwh * mult
        shifted = replace(params, energy_unit_price_per_kwh=scaled_price)
        res = optimize_double_layer(shifted) if double_layer else optimize_single_layer(shifted)
        rows.append(
            SensitivityRow(
                label=label,
                price_multiplier=mult,
                energy_unit_price=scaled_price,
                optimum_total_mm=res.total_thickness_m * 1000.0,
                total_cost=res.total_cost,
                payback_years=res.payback_years,
            )
        )
    return rows
