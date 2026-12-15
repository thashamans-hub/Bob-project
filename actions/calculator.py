from __future__ import annotations

import ast
import math
import operator as op


_ALLOWED_BINOPS = {
    ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv, ast.Mod: op.mod, ast.Pow: op.pow,
}
_ALLOWED_UNARYOPS = {ast.UAdd: op.pos, ast.USub: op.neg}
_ALLOWED_NAMES = {
    "pi": math.pi, "e": math.e, "tau": math.tau,
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "log": math.log, "log10": math.log10, "abs": abs, "round": round,
}


def _safe_eval(expr: str):
    node = ast.parse(expr, mode="eval").body

    def _eval(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if hasattr(ast, "Num") and isinstance(n, ast.Num):  # legacy
            return n.n
        if isinstance(n, ast.BinOp) and type(n.op) in _ALLOWED_BINOPS:
            return _ALLOWED_BINOPS[type(n.op)](_eval(n.left), _eval(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _ALLOWED_UNARYOPS:
            return _ALLOWED_UNARYOPS[type(n.op)](_eval(n.operand))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in _ALLOWED_NAMES:
            fn = _ALLOWED_NAMES[n.func.id]
            args = [_eval(a) for a in n.args]
            return fn(*args)
        if isinstance(n, ast.Name) and n.id in _ALLOWED_NAMES:
            val = _ALLOWED_NAMES[n.id]
            if isinstance(val, (int, float)):
                return val
            raise ValueError(f"'{n.id}' is a function; use {n.id}(...)")
        raise ValueError("Unsupported expression")

    return _eval(node)


def _convert(value: float, from_u: str, to_u: str) -> float | None:
    u = from_u.lower(), to_u.lower()
    # temperature
    if u == ("c", "f"): return value * 9 / 5 + 32
    if u == ("f", "c"): return (value - 32) * 5 / 9
    if u == ("c", "k"): return value + 273.15
    if u == ("k", "c"): return value - 273.15
    # length
    if u == ("km", "miles") or u == ("km", "mi"): return value * 0.621371
    if u == ("miles", "km") or u == ("mi", "km"): return value / 0.621371
    if u == ("m", "ft"): return value * 3.28084
    if u == ("ft", "m"): return value / 3.28084
    if u == ("cm", "in"): return value / 2.54
    if u == ("in", "cm"): return value * 2.54
    # weight
    if u == ("kg", "lb") or u == ("kg", "lbs"): return value * 2.20462
    if u == ("lb", "kg") or u == ("lbs", "kg"): return value / 2.20462
    if u == ("g", "oz"): return value / 28.3495
    if u == ("oz", "g"): return value * 28.3495
    return None


def calculator(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    expr = str(params.get("expression") or params.get("expr") or params.get("query") or "").strip()
    value = params.get("value")
    from_u = str(params.get("from_unit") or params.get("from") or "").strip()
    to_u = str(params.get("to_unit") or params.get("to") or "").strip()

    if from_u and to_u and value is not None:
        try:
            v = float(value)
        except Exception:
            return "Invalid value for conversion."
        out = _convert(v, from_u, to_u)
        if out is None:
            return f"Unsupported conversion: {from_u} -> {to_u}"
        return f"{v:g} {from_u} = {out:.6g} {to_u}"

    if not expr:
        return "Missing expression. Example: '2*(3+4)', 'sqrt(144)', or convert with value/from_unit/to_unit."

    try:
        result = _safe_eval(expr)
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return f"{expr} = {result}"
    except Exception as e:
        return f"Calc error: {e}"


TOOL = {
    "name": "calculator",
    "description": "Safely evaluate math expressions and simple unit conversions (temperature, length, weight).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "expression": {"type": "STRING", "description": "Math expression, e.g. 2*(3+4), sqrt(144), sin(pi/2)"},
            "value": {"type": "NUMBER", "description": "Numeric value for unit conversion"},
            "from_unit": {"type": "STRING", "description": "From unit: c,f,k,km,mi,m,ft,cm,in,kg,lb,g,oz"},
            "to_unit": {"type": "STRING", "description": "To unit"},
        },
    },
    "handler": calculator,
}
