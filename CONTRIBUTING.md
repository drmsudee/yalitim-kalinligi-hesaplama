# Contributing / Katkıda Bulunma

Thank you for your interest in contributing to **yalitim-kalinligi-hesaplama**!

## How to Contribute

1. **Fork** the repository and create a new branch from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. **Make your changes** following the existing modular layout (`src/yalitim_hesaplama/` for application code, `tests/` for unit tests).
3. **Run the test suite** to make sure everything passes:
   ```bash
   python -m unittest discover -s tests -v
   ```
4. **Open a Pull Request** with a clear description of what changed and why.

## Ideas for Contributions

- Present Worth Factor (PWF) with inflation & interest rate modeling
- Additional standard pipe schedules (DN / NPS tables)
- Surface temperature & condensation check for cold pipes
- Multilingual UI switcher (TR / EN)
- PDF report export
