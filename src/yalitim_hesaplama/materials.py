"""Yaygın yalıtım malzemeleri, sıcaklık sınırları ve hazır örnek senaryo tanımları."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class InsulationMaterial:
    """Hazır yalıtım malzemesi özellikleri ve çalışma sıcaklığı aralığı."""

    name: str
    conductivity_w_mk: float
    typical_cost_tl_per_m3: float
    min_temp_c: float
    max_temp_c: float

    def check_temperature_range(self, inner_temp_c: float, outer_temp_c: float) -> str | None:
        """Malzemenin çalışma sıcaklığı sınırları aşılıyorsa uyarı metni döndürür."""
        if self.conductivity_w_mk <= 0:
            return None
        high_t = max(inner_temp_c, outer_temp_c)
        low_t = min(inner_temp_c, outer_temp_c)
        if high_t > self.max_temp_c:
            return (
                f"{self.name} en fazla {self.max_temp_c:.0f} °C için uygundur "
                f"(girilen en yüksek sıcaklık: {high_t:.1f} °C)."
            )
        if low_t < self.min_temp_c:
            return (
                f"{self.name} en düşük {self.min_temp_c:.0f} °C için uygundur "
                f"(girilen en düşük sıcaklık: {low_t:.1f} °C)."
            )
        return None


INSULATION_MATERIALS: tuple[InsulationMaterial, ...] = (
    InsulationMaterial("Özel Değer (Manuel)", 0.0, 0.0, -273.15, 2000.0),
    InsulationMaterial("Taş Yünü (Rockwool)", 0.040, 3500.0, -50.0, 650.0),
    InsulationMaterial("Cam Yünü (Glass Wool)", 0.038, 2800.0, -50.0, 450.0),
    InsulationMaterial("Poliüretan Köpük (PUR)", 0.025, 5200.0, -180.0, 110.0),
    InsulationMaterial("Elastomerik Kauçuk", 0.036, 4600.0, -50.0, 105.0),
    InsulationMaterial("Kalsiyum Silikat", 0.055, 6500.0, 0.0, 650.0),
)

DEFAULT_SCENARIO: dict[str, str] = {
    "boru_ic_cap": "100",
    "boru_dis_cap": "114.3",
    "boru_uzunlugu": "50",
    "ic_sicaklik": "150",
    "dis_sicaklik": "20",
    "ic_tasinim_katsayisi": "1200",
    "dis_tasinim_katsayisi": "12",
    "boru_isi_iletkenligi": "45",
    "birinci_katman_isi_iletkenligi": "0.040",
    "birinci_katman_maliyeti": "3500",
    "ikinci_katman_isi_iletkenligi": "0.036",
    "ikinci_katman_maliyeti": "4600",
    "enerji_fiyati": "3.20",
    "yillik_calisma_suresi": "6000",
    "proje_omru": "5",
    "iskonto_orani": "10",
    "sistem_verimi": "0.85",
    "guvenlik_payi": "10",
}
