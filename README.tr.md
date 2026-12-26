# Optimum Yalıtım Kalınlığı Hesaplama Programı

<p align="center">
  <a href="README.md">🇬🇧 English Documentation</a> •
  <a href="#özellikler">Özellikler</a> •
  <a href="#matematiksel-model">Matematiksel Model</a> •
  <a href="#kurulum-ve-çalıştırma">Kurulum ve Çalıştırma</a> •
  <a href="#proje-yapısı">Proje Yapısı</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Ba%C4%9F%C4%B1ml%C4%B1l%C4%B1k-S%C4%B1f%C4%B1r%20(Sadece%20Stdlib)-2ea44f" alt="Sıfır Bağımlılık">
  <img src="https://img.shields.io/badge/Lisans-MIT-blue.svg" alt="MIT Lisansı">
  <a href="https://github.com/drmsudee/yalitim-kalinligi-hesaplama/actions/workflows/ci.yml">
    <img src="https://github.com/drmsudee/yalitim-kalinligi-hesaplama/actions/workflows/ci.yml/badge.svg" alt="CI Durumu">
  </a>
</p>

Silindirik boru sistemlerinde toplam ömür boyu maliyeti (enerji kaybı/kazancı + yalıtım yatırım maliyeti) minimize eden **optimum yalıtım kalınlığını** hesaplamak için Python ve Tkinter ile geliştirilmiş, harici bağımlılık gerektirmeyen masaüstü uygulaması ve modüler hesaplama kütüphanesi.

![Uygulama Ekran Görüntüsü](docs/screenshot.png)

---

## Özellikler

- **Tek ve Çift Katmanlı Optimizasyon:** Proje ömrü boyunca toplam maliyeti en aza indiren yalıtım kalınlığını (veya kalınlık çiftini) 1 mm hassasiyetle bulur.
- **Sıcak ve Soğuk Hat Desteği:** Hem ısı kaybı ($T_i > T_o$) hem de soğutma hatlarındaki ısı kazancı ($T_i < T_o$) senaryolarını doğru hesaplar.
- **Mühendislik ve Ekonomi Çıktıları:** Yalıtımsız duruma göre ısı transferi karşılaştırması, yıllık enerji tasarrufu (TL ve %), basit geri ödeme süresi ve kritik yalıtım yarıçapı ($r_{\text{cr}}$) analizi sunar.
- **Dahili Kalınlık–Maliyet Grafiği:** Ekstra paket kurmadan enerji maliyeti, yatırım maliyeti, toplam maliyet eğrisi ve optimum noktayı görselleştirir.
- **Hazır Malzeme & Örnek Senaryo:** Taş yünü, cam yünü, poliüretan köpük, elastomerik kauçuk ve kalsiyum silikat hazır değerleri ile tek tıkla örnek senaryo doldurma.
- **CSV Dışa Aktarım:** Tüm kalınlık–maliyet eğrisini Excel veya Python’da incelemek üzere `.csv` olarak kaydeder.

---

## Matematiksel Model

Uzunluğu $L$, iç yarıçapı $r_1$, dış yarıçapı $r_2$ ve en fazla iki yalıtım katmanına ($r_3, r_4$) sahip silindirik bir borunun toplam ısıl direnci:

$$
R_{\text{toplam}} = \frac{1}{h_i \cdot 2\pi r_1 L} + \frac{\ln(r_2 / r_1)}{2\pi k_{\text{boru}} L} + \frac{\ln(r_3 / r_2)}{2\pi k_1 L} + \frac{\ln(r_4 / r_3)}{2\pi k_2 L} + \frac{1}{h_o \cdot 2\pi r_4 L}
$$

Isı transfer hızı ve kritik yalıtım yarıçapı:

$$
Q = \frac{|T_i - T_o|}{R_{\text{toplam}}}, \qquad r_{\text{cr}} = \frac{k_{\text{dış}}}{h_o}
$$

Optimizasyon, $N$ yıllık proje ömrü boyunca toplam maliyeti minimize eder:

$$
C_{\text{toplam}} = N \cdot \left(\frac{Q \cdot t_{\text{yıl}}}{1000} \cdot P_{\text{enerji}}\right) + \sum_{j} \pi (r_{j,\text{dış}}^2 - r_{j,\text{iç}}^2) L \cdot c_j
$$

---

## Kurulum ve Çalıştırma

Herhangi bir harici kütüphane kurulumu gerekmez; Python 3.10+ standart kütüphanesi yeterlidir.

### Doğrudan Çalıştırma

```bash
git clone https://github.com/drmsudee/yalitim-kalinligi-hesaplama.git
cd yalitim-kalinligi-hesaplama
python ISI.py
```

### Python Paketi Olarak Kurulum

```bash
pip install -e .
yalitim-hesapla
# veya
python -m yalitim_hesaplama
```

### Kütüphane Olarak Kullanım

```python
from yalitim_hesaplama import PipeParameters, optimize_single_layer

params = PipeParameters(
    inner_diameter_mm=100,
    outer_diameter_mm=114.3,
    pipe_length_m=50,
    inner_temp_c=150,
    outer_temp_c=20,
    inner_convection_w_m2k=1200,
    outer_convection_w_m2k=12,
    pipe_conductivity_w_mk=45,
    layer1_conductivity_w_mk=0.040,
    layer1_unit_cost_per_m3=3500,
    energy_unit_price_per_kwh=3.20,
    annual_operating_hours=6000,
    project_lifetime_years=5,
)

sonuc = optimize_single_layer(params)
print(f"Optimum kalınlık: {sonuc.layer1_thickness_m * 100:.2f} cm")
print(f"Yıllık tasarruf: {sonuc.annual_savings:,.2f} TL (%{sonuc.savings_percent:.1f})")
```

---

## Testleri Çalıştırma

```bash
python -m unittest discover -s tests -v
```

---

## Proje Yapısı

```text
yalitim-kalinligi-hesaplama/
├── .github/workflows/ci.yml        # Otomatik test ve ruff kod denetimi
├── docs/screenshot.png             # Uygulama ekran görüntüsü
├── src/yalitim_hesaplama/
│   ├── __init__.py                 # Paket arayüzü
│   ├── __main__.py                 # `python -m yalitim_hesaplama` giriş noktası
│   ├── models.py                   # Veri modelleri ve girdi doğrulama
│   ├── materials.py                # Hazır malzeme değerleri ve örnek senaryo
│   ├── thermal.py                  # Isı transferi ve optimizasyon motoru
│   └── gui.py                      # Modern ttk masaüstü arayüzü ve grafik
├── tests/test_thermal.py           # Birim testleri
├── ISI.py                          # Geriye dönük uyumlu başlatıcı
├── pyproject.toml                  # Paket yapılandırması ve komut tanımı
├── CONTRIBUTING.md                 # Katkı rehberi
├── LICENSE                         # MIT Lisansı
├── README.md                       # İngilizce dokümantasyon
└── README.tr.md                    # Türkçe dokümantasyon
```

---

## Lisans

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır.
