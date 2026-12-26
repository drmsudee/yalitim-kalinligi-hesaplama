# Optimum Yalıtım Kalınlığı Hesaplama Programı

<p align="center">
  <a href="https://drmsudee.github.io/yalitim-kalinligi-hesaplama/">🌐 Canlı Web Demosu</a> •
  <a href="README.md">🇬🇧 English Documentation</a> •
  <a href="#özellikler">Özellikler</a> •
  <a href="#matematiksel-model">Matematiksel Model</a> •
  <a href="#kurulum-ve-çalıştırma">Kurulum ve Çalıştırma</a> •
  <a href="#proje-yapısı">Proje Yapısı</a>
</p>

<p align="center">
  <a href="https://drmsudee.github.io/yalitim-kalinligi-hesaplama/">
    <img src="https://img.shields.io/badge/Canl%C4%B1%20Demo-GitHub%20Pages-1f6feb?logo=githubpages&logoColor=white" alt="Canlı Demo">
  </a>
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

- **Tek ve Çift Katmanlı Optimizasyon:** Proje ömrü boyunca **toplam maliyetin bugünkü değerini** en aza indiren yalıtım kalınlığını 1 mm hassasiyetle bulur; çift katmanda katmanlar arası arayüz sıcaklığını ($T_{\text{arayüz}}$) hesaplayarak malzeme sıcaklık sınırlarını, ayarlanabilir **sıcaklık güvenlik payını** ve **ticari kalınlığa yuvarlama sonrası sıcaklık güvenliğini** doğrudan doğrular.
- **Paranın Zaman Değeri (PWF) ve Sistem Verimi:** Reel iskonto oranı ($r$) ile Bugünkü Değer Faktörü ($\text{PWF}$) ve kazan verimi / soğutma COP ($\eta$, yüzde girişine karşı korumalı) hesabını içerir.
- **Duyarlılık Analizi (±%20):** Enerji birim fiyatı -%20 / Baz / +%20 değiştiğinde optimum kalınlık, toplam maliyetin bugünkü değeri ve geri ödeme süresinin nasıl değiştiğini otomatik tablo hâlinde sunar.
- **Mühendislik ve Ticari Öneriler:** Yalıtımsız duruma göre ısı transferi, yıllık tasarruf (TL ve %), basit geri ödeme süresi, kritik yarıçap ($r_{\text{cr}}$), dış yüzey / arayüz sıcaklığı ve katman bazlı ticari kalınlık önerisi.
- **Sıcak ve Soğuk Hat Desteği:** Hem ısı kaybı ($T_i > T_o$) hem ısı kazancı ($T_i < T_o$) senaryolarını destekler; mutlak sıfır, `NaN`/`Inf` ve binlik nokta giriş hatalarını engeller.
- **Dahili Maliyet Eğrisi ve CSV Dışa Aktarım:** Harici kütüphane gerektirmeden temiz eksen kırpmalı grafik çizer ve eğriyi `.csv` olarak kaydeder.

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

Optimizasyon, $N$ yıllık proje ömrü, reel iskonto oranı $r$ ve kazan verimi / COP değeri $\eta$ için toplam maliyetin bugünkü değerini minimize eder:

$$
\text{PWF} = \begin{cases} N & r = 0 \\ \dfrac{1 - (1 + r)^{-N}}{r} & r > 0 \end{cases}, \qquad
C_{\text{toplam}} = \text{PWF} \cdot \left(\frac{Q / \eta \cdot t_{\text{yıl}}}{1000} \cdot P_{\text{enerji}}\right) + \sum_{j} \pi (r_{j,\text{dış}}^2 - r_{j,\text{iç}}^2) L \cdot c_j
$$

---

## Varsayımlar ve Sınırlamalar

Modelin şeffaf ve güvenilir yorumlanabilmesi için aşağıdaki kabuller dikkate alınmalıdır:

- **Yalnızca malzeme hacmi maliyeti:** Yatırım maliyeti hacimsel birim fiyat ($\text{TL/m}^3 \times V$) üzerinden hesaplanır; işçilik, sac/PVC kaplama ve bakım giderleri hariçtir. Bu nedenle basit geri ödeme süresi iyimser bir alt sınır olarak değerlendirilmelidir.
- **Kararlı rejim ve sabit katsayılar:** Isı iletkenliği ($k$) ve taşınım katsayıları ($h_i, h_o$) sıcaklıktan bağımsız sabit kabul edilir; dış yüzey ışınım etkisi $h_o$ içinde varsayılır.
- **Soğuk hat yoğuşma kontrolü:** Soğuk hatlarda ($T_i < T_o$) model yalnızca ekonomik optimizasyon yapar; çiğ noktası / yüzey yoğuşması kontrolü ayrıca değerlendirilmelidir.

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
├── docs/
│   ├── index.html                  # GitHub Pages web hesaplayıcı
│   ├── app.js                      # İnteraktif arayüz, grafik ve CSV aktarım
│   ├── thermal.js                  # Tarayıcı tarafı ısıl ve ekonomik motor
│   ├── styles.css                  # Duyarlı web stilleri
│   └── screenshot.png              # Uygulama ekran görüntüsü
├── src/yalitim_hesaplama/
│   ├── __init__.py                 # Paket arayüzü
│   ├── __main__.py                 # `python -m yalitim_hesaplama` giriş noktası
│   ├── models.py                   # Veri modelleri ve girdi doğrulama
│   ├── parsing.py                  # Tkinter bağımsız sayısal girdi ayrıştırıcı
│   ├── materials.py                # Hazır malzeme değerleri ve sıcaklık sınırları
│   ├── thermal.py                  # Isı transferi, arayüz sıcaklığı ve kısıtlı optimizasyon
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
