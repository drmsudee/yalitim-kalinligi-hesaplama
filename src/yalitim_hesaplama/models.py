"""Veri modelleri: girdi parametreleri ve optimizasyon çıktıları."""

from __future__ import annotations

from dataclasses import dataclass, field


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
    layer2_conductivity_w_mk: float | None = None
    layer2_unit_cost_per_m3: float | None = None

    @property
    def inner_radius_m(self) -> float:
        return self.inner_diameter_mm / 2000.0

    @property
    def outer_radius_m(self) -> float:
        return self.outer_diameter_mm / 2000.0

    def validate(self, require_second_layer: bool = False) -> None:
        """Tüm fiziksel ve ekonomik sınır koşullarını doğrular."""
        if self.inner_diameter_mm <= 0 or self.outer_diameter_mm <= 0 or self.pipe_length_m <= 0:
            raise ValueError("Çap ve uzunluk değerleri sıfırdan büyük olmalıdır.")

        if self.outer_diameter_mm <= self.inner_diameter_mm:
            raise ValueError("Boru dış çapı, boru iç çapından büyük olmalıdır.")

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

        if require_second_layer:
            if self.layer2_conductivity_w_mk is None or self.layer2_unit_cost_per_m3 is None:
                raise ValueError("2. katman ısı iletkenliği ve birim maliyeti girilmelidir.")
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
    cost_curve: list[CostPoint] = field(default_factory=list)

    @property
    def total_thickness_m(self) -> float:
        return self.layer1_thickness_m + self.layer2_thickness_m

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
