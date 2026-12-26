"""Silindirik boru sistemleri için ısı transferi ve optimum yalıtım motoru."""

from __future__ import annotations

import math

from .models import CostPoint, OptimizationResult, PipeParameters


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


def annual_energy_cost(heat_transfer_w: float, annual_hours: float, energy_unit_price: float) -> float:
    """Yıllık enerji kaybı/kazancı maliyetini hesaplar."""
    return (heat_transfer_w * annual_hours / 1000.0) * energy_unit_price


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
    max_thickness_mm: int = 300,
    step_mm: int = 1,
) -> OptimizationResult:
    """Tek katmanlı yalıtımda toplam maliyeti minimize eden kalınlığı bulur."""
    params.validate(require_second_layer=False)

    r_in = params.inner_radius_m
    r_out = params.outer_radius_m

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
    bare_annual_cost = annual_energy_cost(bare_q, params.annual_operating_hours, params.energy_unit_price_per_kwh)

    best: OptimizationResult | None = None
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
        annual_cost = annual_energy_cost(q_w, params.annual_operating_hours, params.energy_unit_price_per_kwh)
        lifetime_energy = annual_cost * params.project_lifetime_years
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

        if best is None or total < best.total_cost:
            best = OptimizationResult(
                layer1_thickness_m=thickness_m,
                layer2_thickness_m=0.0,
                heat_transfer_w=q_w,
                bare_heat_transfer_w=bare_q,
                annual_energy_cost=annual_cost,
                bare_annual_energy_cost=bare_annual_cost,
                lifetime_energy_cost=lifetime_energy,
                investment_cost=inv_cost,
                total_cost=total,
                critical_radius_m=critical_insulation_radius(
                    params.layer1_conductivity_w_mk, params.outer_convection_w_m2k
                ),
                project_lifetime_years=params.project_lifetime_years,
                cost_curve=curve,
            )

    assert best is not None
    return OptimizationResult(
        layer1_thickness_m=best.layer1_thickness_m,
        layer2_thickness_m=0.0,
        heat_transfer_w=best.heat_transfer_w,
        bare_heat_transfer_w=best.bare_heat_transfer_w,
        annual_energy_cost=best.annual_energy_cost,
        bare_annual_energy_cost=best.bare_annual_energy_cost,
        lifetime_energy_cost=best.lifetime_energy_cost,
        investment_cost=best.investment_cost,
        total_cost=best.total_cost,
        critical_radius_m=best.critical_radius_m,
        project_lifetime_years=best.project_lifetime_years,
        cost_curve=curve,
    )


def optimize_double_layer(
    params: PipeParameters,
    max_layer_thickness_mm: int = 200,
    step_mm: int = 2,
) -> OptimizationResult:
    """İki katmanlı yalıtımda toplam maliyeti minimize eden kalınlık çiftini bulur."""
    params.validate(require_second_layer=True)
    assert params.layer2_conductivity_w_mk is not None
    assert params.layer2_unit_cost_per_m3 is not None

    r_in = params.inner_radius_m
    r_out = params.outer_radius_m
    k1 = params.layer1_conductivity_w_mk
    k2 = params.layer2_conductivity_w_mk
    c1 = params.layer1_unit_cost_per_m3
    c2 = params.layer2_unit_cost_per_m3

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
    bare_annual_cost = annual_energy_cost(bare_q, params.annual_operating_hours, params.energy_unit_price_per_kwh)

    best_total = math.inf
    best_t1_mm = 0
    best_t2_mm = 0
    best_q = bare_q
    best_annual = bare_annual_cost
    best_lifetime_energy = bare_annual_cost * params.project_lifetime_years
    best_inv = 0.0

    # Toplam kalınlığa göre en iyi maliyet zarfı (grafik için)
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
            annual_cost = annual_energy_cost(q_w, params.annual_operating_hours, params.energy_unit_price_per_kwh)
            lifetime_energy = annual_cost * params.project_lifetime_years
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

    # Hassas 1 mm yerel iyileştirme (±step_mm çevresinde)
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
                annual_cost = annual_energy_cost(q_w, params.annual_operating_hours, params.energy_unit_price_per_kwh)
                lifetime_energy = annual_cost * params.project_lifetime_years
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

    curve = [envelope[k] for k in sorted(envelope.keys())]
    outer_k = k2 if best_t2_mm > 0 else k1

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
        cost_curve=curve,
    )
