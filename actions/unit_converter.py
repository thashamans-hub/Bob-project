from __future__ import annotations


_UNITS = {
    # length to meters
    "m": 1.0, "meter": 1.0, "meters": 1.0,
    "km": 1000.0, "kilometer": 1000.0, "kilometers": 1000.0,
    "cm": 0.01, "centimeter": 0.01, "centimeters": 0.01,
    "mm": 0.001, "millimeter": 0.001, "millimeters": 0.001,
    "mi": 1609.344, "mile": 1609.344, "miles": 1609.344,
    "yd": 0.9144, "yard": 0.9144, "yards": 0.9144,
    "ft": 0.3048, "foot": 0.3048, "feet": 0.3048,
    "in": 0.0254, "inch": 0.0254, "inches": 0.0254,
}
_WEIGHT = {
    "kg": 1.0, "kilogram": 1.0, "kilograms": 1.0,
    "g": 0.001, "gram": 0.001, "grams": 0.001,
    "lb": 0.45359237, "lbs": 0.45359237, "pound": 0.45359237, "pounds": 0.45359237,
    "oz": 0.028349523125, "ounce": 0.028349523125, "ounces": 0.028349523125,
}
_TEMP = {"c", "celsius", "f", "fahrenheit", "k", "kelvin"}


def _norm(u: str) -> str:
    return str(u or "").strip().lower()


def _convert_temp(value: float, frm: str, to: str) -> float:
    f, t = _norm(frm), _norm(to)
    # to Celsius
    if f in {"c", "celsius"}:
        c = value
    elif f in {"f", "fahrenheit"}:
        c = (value - 32) * 5 / 9
    elif f in {"k", "kelvin"}:
        c = value - 273.15
    else:
        raise ValueError("Unsupported temperature unit")
    if t in {"c", "celsius"}:
        return c
    if t in {"f", "fahrenheit"}:
        return c * 9 / 5 + 32
    if t in {"k", "kelvin"}:
        return c + 273.15
    raise ValueError("Unsupported temperature unit")


def unit_converter(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    try:
        value = float(params.get("value"))
    except Exception:
        return "Missing or invalid numeric value."
    frm = _norm(params.get("from_unit") or params.get("from") or params.get("src"))
    to = _norm(params.get("to_unit") or params.get("to") or params.get("dst"))
    if not frm or not to:
        return "Missing from_unit/to_unit."

    try:
        if frm in _TEMP or to in _TEMP:
            out = _convert_temp(value, frm, to)
            return f"{value:g} {frm} = {out:g} {to}"
        if frm in _UNITS and to in _UNITS:
            out = value * _UNITS[frm] / _UNITS[to]
            return f"{value:g} {frm} = {out:g} {to}"
        if frm in _WEIGHT and to in _WEIGHT:
            out = value * _WEIGHT[frm] / _WEIGHT[to]
            return f"{value:g} {frm} = {out:g} {to}"
        return "Unsupported unit conversion. Supported: length, weight, temperature."
    except Exception as e:
        return f"Conversion error: {e}"


TOOL = {
    "name": "unit_converter",
    "description": "Convert common units: length (m/km/mi/ft/in...), weight (kg/g/lb/oz), temperature (C/F/K).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "value": {"type": "NUMBER", "description": "Numeric value"},
            "from_unit": {"type": "STRING", "description": "Source unit"},
            "to_unit": {"type": "STRING", "description": "Target unit"},
        },
        "required": ["value", "from_unit", "to_unit"],
    },
    "handler": unit_converter,
}
