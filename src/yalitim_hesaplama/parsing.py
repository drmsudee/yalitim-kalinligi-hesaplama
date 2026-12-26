"""Tkinter bağımlılığı olmadan kullanıcı sayısal girdi ayrıştırma ve doğrulama."""

from __future__ import annotations

import math
import re

_THOUSANDS_DOT_RE = re.compile(r"^[+-]?[1-9]\d{0,2}(\.\d{3})+$")


def parse_user_number(raw_text: str, field_name: str) -> float:
    """Kullanıcı girdisini doğrular; binlik nokta (1.200) ve NaN/Inf girişlerini engeller."""
    cleaned = raw_text.strip()
    if cleaned == "":
        raise ValueError(f"{field_name} boş bırakılamaz.")

    if "." in cleaned and "," in cleaned:
        raise ValueError(
            f"{field_name} için binlik ayırıcı kullanmayınız. "
            "Örneğin 1200 için '1200', ondalık için '12.5' veya '12,5' yazınız."
        )

    if _THOUSANDS_DOT_RE.match(cleaned):
        raise ValueError(
            f"{field_name} için '{cleaned}' binlik ayırıcı gibi görünüyor. "
            "Lütfen binlik nokta kullanmadan yazınız (ör. 1200); ondalık ise virgül kullanınız (ör. 1,2)."
        )

    normalized = cleaned.replace(",", ".")
    try:
        value = float(normalized)
    except ValueError as exc:
        raise ValueError(f"{field_name} için geçerli bir sayı giriniz.") from exc

    if not math.isfinite(value):
        raise ValueError(f"{field_name} geçerli ve sonlu bir sayı olmalıdır.")
    return value
