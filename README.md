# Optimum Pipe Insulation Thickness Calculator

<p align="center">
  <a href="README.tr.md">🇹🇷 Türkçe Dokümantasyon</a> •
  <a href="#features">Features</a> •
  <a href="#mathematical-model">Mathematical Model</a> •
  <a href="#installation--usage">Installation & Usage</a> •
  <a href="#project-structure">Project Structure</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Dependencies-Zero%20(Stdlib%20Only)-2ea44f" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License">
  <a href="https://github.com/drmsudee/yalitim-kalinligi-hesaplama/actions/workflows/ci.yml">
    <img src="https://github.com/drmsudee/yalitim-kalinligi-hesaplama/actions/workflows/ci.yml/badge.svg" alt="CI Status">
  </a>
</p>

A zero-dependency Python & Tkinter desktop application and reusable thermal engineering package for calculating the **optimum insulation thickness** of cylindrical piping systems by minimizing total lifetime cost (energy loss/gain + insulation investment).

![Application Screenshot](docs/screenshot.png)

---

## Features

- **Single & Double-Layer Optimization:** Finds the thickness (or thickness pair) minimizing total cost over the project lifetime with 1 mm resolution.
- **Hot & Cold Pipe Support:** Handles both heat loss ($T_i > T_o$) and heat gain ($T_i < T_o$) scenarios accurately.
- **Economic & Thermal Insights:** Computes bare-pipe vs. insulated heat transfer, annual energy savings (amount & %), simple payback period, and critical radius of insulation ($r_{\text{cr}}$).
- **Interactive Cost–Thickness Curve:** Built-in vector chart displaying lifetime energy cost, investment cost, total cost U-curve, and optimum point — with **zero external libraries**.
- **Material Presets & Example Scenario:** Quick presets for Rockwool, Glass Wool, PUR Foam, Elastomeric Rubber, and Calcium Silicate, plus one-click sample inputs.
- **CSV Export:** Export the full thickness–cost curve to CSV for further analysis in Excel or Python.

---

## Mathematical Model

For a cylindrical pipe of length $L$, inner radius $r_1$, outer radius $r_2$, and up to two insulation layers ($r_3, r_4$), the total thermal resistance is:

$$
R_{\text{total}} = \frac{1}{h_i \cdot 2\pi r_1 L} + \frac{\ln(r_2 / r_1)}{2\pi k_{\text{pipe}} L} + \frac{\ln(r_3 / r_2)}{2\pi k_1 L} + \frac{\ln(r_4 / r_3)}{2\pi k_2 L} + \frac{1}{h_o \cdot 2\pi r_4 L}
$$

The heat transfer rate and critical insulation radius are:

$$
Q = \frac{|T_i - T_o|}{R_{\text{total}}}, \qquad r_{\text{cr}} = \frac{k_{\text{outer}}}{h_o}
$$

The optimization minimizes the total cost over a project lifetime of $N$ years:

$$
C_{\text{total}} = N \cdot \left(\frac{Q \cdot t_{\text{year}}}{1000} \cdot P_{\text{energy}}\right) + \sum_{j} \pi (r_{j,\text{out}}^2 - r_{j,\text{in}}^2) L \cdot c_j
$$

---

## Installation & Usage

No third-party packages are required — Python 3.10+ standard library (`tkinter`, `math`, `csv`) is sufficient.

### Run Directly

```bash
git clone https://github.com/drmsudee/yalitim-kalinligi-hesaplama.git
cd yalitim-kalinligi-hesaplama
python ISI.py
```

### Install as a Python Package

```bash
pip install -e .
yalitim-hesapla
# or
python -m yalitim_hesaplama
```

### Use as a Library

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

result = optimize_single_layer(params)
print(f"Optimum thickness: {result.layer1_thickness_m * 100:.2f} cm")
print(f"Annual savings: {result.annual_savings:,.2f} TL ({result.savings_percent:.1f}%)")
```

---

## Running Tests

```bash
python -m unittest discover -s tests -v
```

---

## Project Structure

```text
yalitim-kalinligi-hesaplama/
├── .github/workflows/ci.yml        # Automated tests & ruff linting
├── docs/screenshot.png             # Desktop UI screenshot
├── src/yalitim_hesaplama/
│   ├── __init__.py                 # Public package API
│   ├── __main__.py                 # `python -m yalitim_hesaplama` entry point
│   ├── models.py                   # Parameter & result dataclasses with validation
│   ├── materials.py                # Insulation material presets & sample scenario
│   ├── thermal.py                  # Heat transfer & single/double-layer optimizers
│   └── gui.py                      # Modern ttk desktop GUI & Canvas cost chart
├── tests/test_thermal.py           # Unit tests for thermal & economic engine
├── ISI.py                          # Backwards-compatible quick launcher
├── pyproject.toml                  # Package metadata & CLI entry point
├── CONTRIBUTING.md                 # Contribution guidelines
├── LICENSE                         # MIT License
├── README.md                       # English documentation
└── README.tr.md                    # Turkish documentation
```

---

## License

This project is licensed under the [MIT License](LICENSE).
