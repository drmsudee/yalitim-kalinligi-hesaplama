"""Veri modelleri: girdi parametreleri, duyarlılık satırları ve optimizasyon çıktıları."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

ABSOLUTE_ZERO_C = -273.15
MAX_SYSTEM_EFFICIENCY_OR_COP = 10.0


def _ensure_finite(name: str, value: float) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} geçerli ve sonlu bir sayı olmalıdır.")


@dataclass(frozen=True)
class PipeParameters:
    """Silindirik boru ve yalıtım optimizasyonu için mühendislik parametreleri."""

    inner_diameter_mm: float
    outer_diameter_mm: float
    pipe_length_m: float
    inner_temp_c: float
    outer_temp_c: float
    inner_convection_w_m2k: float
    outer_convection_w_m2k: float
    pipe_conductivity_w_mk: float
    layer1_conductivity_w_mk: float
    layer1_unit_cost_per_m3: float
    energy_unit_price_per_kwh: float
    annual_operating_hours: float
    project_lifetime_years: float = 1.0
    discount_rate_percent: float = 0.0
    system_efficiency: float = 1.0
    layer2_conductivity_w_mk: float | None = None
    layer2_unit_cost_per_m3: float | None = None
    layer1_min_temp_c: float | None = None
    layer1_max_temp_c: float | None = None
    layer2_min_temp_c: float | None = None
    layer2_max_temp_c: float | None = None
    temp_safety_margin_c: float = 0.0

    @property
    def inner_radius_m(self) -> float:
        return self.inner_diameter_mm / 2000.0

    @property
    def outer_radius_m(self) -> float:
        return self.outer_diameter_mm / 2000.0

    def validate(self, require_second_layer: bool = False) -> None:
        """Tüm fiziksel ve ekonomik sınır koşullarını doğrular."""
        required_fields = (
            ("Boru iç çapı", self.inner_diameter_mm),
            ("Boru dış çapı", self.outer_diameter_mm),
            ("Boru uzunluğu", self.pipe_length_m),
            ("İç akışkan sıcaklığı", self.inner_temp_c),
            ("Dış ortam sıcaklığı", self.outer_temp_c),
            ("İç taşınım katsayısı", self.inner_convection_w_m2k),
            ("Dış taşınım katsayısı", self.outer_convection_w_m2k),
            ("Boru ısı iletkenliği", self.pipe_conductivity_w_mk),
            ("1. katman ısı iletkenliği", self.layer1_conductivity_w_mk),
            ("1. katman birim maliyeti", self.layer1_unit_cost_per_m3),
            ("Enerji birim fiyatı", self.energy_unit_price_per_kwh),
            ("Yıllık çalışma süresi", self.annual_operating_hours),
            ("Proje ömrü", self.project_lifetime_years),
            ("Reel iskonto oranı", self.discount_rate_percent),
            ("Sistem verimi / COP", self.system_efficiency),
            ("Sıcaklık güvenlik payı", self.temp_safety_margin_c),
        )
        for field_name, val in required_fields:
            _ensure_finite(field_name, val)

        if self.inner_diameter_mm <= 0 or self.outer_diameter_mm <= 0 or self.pipe_length_m <= 0:
            raise ValueError("Çap ve uzunluk değerleri sıfırdan büyük olmalıdır.")

        if self.outer_diameter_mm <= self.inner_diameter_mm:
            raise ValueError("Boru dış çapı, boru iç çapından büyük olmalıdır.")

        if self.inner_temp_c < ABSOLUTE_ZERO_C or self.outer_temp_c < ABSOLUTE_ZERO_C:
            raise ValueError("Sıcaklık değerleri mutlak sıfırdan (-273.15 °C) düşük olamaz.")

        if (
            self.inner_convection_w_m2k <= 0
            or self.outer_convection_w_m2k <= 0
            or self.pipe_conductivity_w_mk <= 0
            or self.layer1_conductivity_w_mk <= 0
        ):
            raise ValueError("Isı iletim ve taşınım katsayıları sıfırdan büyük olmalıdır.")

        if self.layer1_unit_cost_per_m3 < 0 or self.energy_unit_price_per_kwh < 0:
            raise ValueError("Maliyet ve enerji fiyatı değerleri negatif olamaz.")

        if self.annual_operating_hours <= 0 or self.annual_operating_hours > 8760:
            raise ValueError("Yıllık çalışma süresi 0 ile 8760 saat arasında olmalıdır.")

        if self.project_lifetime_years <= 0:
            raise ValueError("Proje ömrü sıfırdan büyük olmalıdır.")

        if self.discount_rate_percent < 0:
            raise ValueError("Reel iskonto oranı negatif olamaz.")

        if self.temp_safety_margin_c < 0:
            raise ValueError("Sıcaklık güvenlik payı negatif olamaz.")

        if self.system_efficiency <= 0:
            raise ValueError("Sistem verimi / COP sıfırdan büyük olmalıdır.")

        if self.system_efficiency > MAX_SYSTEM_EFFICIENCY_OR_COP:
            raise ValueError(
                f"Sistem verimi / COP değeri {MAX_SYSTEM_EFFICIENCY_OR_COP:g} üstünde olamaz. "
                "Kazan verimini yüzde (ör. 85) yerine ondalık (ör. 0.85) giriniz."
            )

        if require_second_layer:
            if self.layer2_conductivity_w_mk is None or self.layer2_unit_cost_per_m3 is None:
                raise ValueError("2. katman ısı iletkenliği ve birim maliyeti girilmelidir.")
            _ensure_finite("2. katman ısı iletkenliği", self.layer2_conductivity_w_mk)
            _ensure_finite("2. katman birim maliyeti", self.layer2_unit_cost_per_m3)
            if self.layer2_conductivity_w_mk <= 0:
                raise ValueError("2. katman ısı iletkenliği sıfırdan büyük olmalıdır.")
            if self.layer2_unit_cost_per_m3 < 0:
                raise ValueError("2. katman birim maliyeti negatif olamaz.")


@dataclass(frozen=True)
class CostPoint:
    """Belirli bir yalıtım kalınlığındaki maliyet kırılımı."""

    thickness_mm: float
    energy_cost: float
    investment_cost: float
    total_cost: float


@dataclass(frozen=True)
class SensitivityRow:
    """Enerji fiyatı duyarlılık analizi senaryo satırı."""

    label: str
    price_multiplier: float
    energy_unit_price: float
    optimum_total_mm: float
    total_cost: float
    payback_years: float | None


@dataclass(frozen=True)
class OptimizationResult:
    """Optimum yalıtım analizi sonuçları."""

    layer1_thickness_m: float
    layer2_thickness_m: float
    heat_transfer_w: float
    bare_heat_transfer_w: float
    annual_energy_cost: float
    bare_annual_energy_cost: float
    lifetime_energy_cost: float
    investment_cost: float
    total_cost: float
    critical_radius_m: float
    project_lifetime_years: float
    pwf: float
    recommended_layer1_commercial_mm: int
    recommended_layer2_commercial_mm: int
    commercial_recommendation_text: str
    interface_temp_c: float | None = None
    outer_surface_temp_c: float | None = None
    hit_upper_bound: bool = False
    warnings: list[str] = field(default_factory=list)
    cost_curve: list[CostPoint] = field(default_factory=list)

    @property
    def total_thickness_m(self) -> float:
        return self.layer1_thickness_m + self.layer2_thickness_m

    @property
    def recommended_commercial_mm(self) -> int:
        return self.recommended_layer1_commercial_mm + self.recommended_layer2_commercial_mm

    @property
    def annual_savings(self) -> float:
        return self.bare_annual_energy_cost - self.annual_energy_cost

    @property
    def savings_percent(self) -> float:
        if self.bare_annual_energy_cost <= 0:
            return 0.0
        return (self.annual_savings / self.bare_annual_energy_cost) * 100.0

    @property
    def payback_years(self) -> float | None:
        if self.investment_cost <= 0:
            return 0.0
        if self.annual_savings <= 0:
            return None
        return self.investment_cost / self.annual_savings
