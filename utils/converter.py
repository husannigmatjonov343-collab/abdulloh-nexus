"""Birlik konvertori (sof funksiyalar)."""
from __future__ import annotations

import re

# Har bir kategoriya: birlik -> asosiy birlikka nisbat
UNITS: dict[str, dict[str, float]] = {
    "length": {"mm": 0.001, "cm": 0.01, "m": 1, "km": 1000, "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344},
    "mass": {"mg": 0.000001, "g": 0.001, "kg": 1, "t": 1000, "oz": 0.028349523125, "lb": 0.45359237},
    "speed": {"m/s": 1, "km/h": 1 / 3.6, "mph": 0.44704, "knot": 0.514444},
    "area": {"m2": 1, "km2": 1_000_000, "ha": 10_000, "sotix": 100, "ft2": 0.09290304, "acre": 4046.8564224},
    "volume": {"ml": 0.001, "l": 1, "m3": 1000, "gal": 3.785411784, "cup": 0.24},
    "data": {"b": 1, "kb": 1024, "mb": 1024**2, "gb": 1024**3, "tb": 1024**4},
    "time": {"s": 1, "min": 60, "h": 3600, "day": 86400, "week": 604800},
    "temperature": {"c": 1, "f": 1, "k": 1},  # maxsus formula
}

ALIASES = {
    "metr": "m", "km/soat": "km/h", "kmh": "km/h", "gramm": "g", "kilogramm": "kg", "tonna": "t",
    "litr": "l", "sek": "s", "sec": "s", "soat": "h", "kun": "day", "hafta": "week", "daqiqa": "min",
    "°c": "c", "°f": "f", "celsius": "c", "fahrenheit": "f", "kelvin": "k", "m²": "m2", "km²": "km2",
    "m³": "m3", "mile": "mi", "foot": "ft", "inch": "in", "kmph": "km/h", "ms": "m/s",
}


class ConvertError(ValueError):
    pass


def _norm(unit: str) -> str:
    unit = unit.strip().lower()
    return ALIASES.get(unit, unit)


def _convert_temperature(value: float, src: str, dst: str) -> float:
    if src == "f":
        celsius = (value - 32) * 5 / 9
    elif src == "k":
        celsius = value - 273.15
    else:
        celsius = value
    if dst == "f":
        return celsius * 9 / 5 + 32
    if dst == "k":
        return celsius + 273.15
    return celsius


def convert(category: str, value: float, src: str, dst: str) -> float:
    if category not in UNITS:
        raise ConvertError("category")
    src, dst = _norm(src), _norm(dst)
    units = UNITS[category]
    if src not in units or dst not in units:
        raise ConvertError("unit")
    if category == "temperature":
        return _convert_temperature(value, src, dst)
    return value * units[src] / units[dst]


_INPUT_RE = re.compile(r"^\s*(-?\d+(?:[.,]\d+)?)\s*([^\s]+)\s+(?:to\s+|ga\s+|в\s+|->\s*)?([^\s]+)\s*$", re.IGNORECASE)


def parse_and_convert(category: str, text: str) -> tuple[float, str, float, str]:
    """'10 km m' yoki '10 km to m' -> (10, 'km', 10000, 'm')"""
    match = _INPUT_RE.match(text or "")
    if not match:
        raise ConvertError("format")
    value = float(match.group(1).replace(",", "."))
    if abs(value) > 1e15:
        raise ConvertError("big")
    src, dst = _norm(match.group(2)), _norm(match.group(3))
    return value, src, convert(category, value, src, dst), dst


def format_number(value: float) -> str:
    if value == int(value) and abs(value) < 1e15:
        return str(int(value))
    return f"{value:.6g}"
