from __future__ import annotations

import statistics


def math_stats(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    nums = params.get("numbers") or params.get("values") or []
    if isinstance(nums, str):
        # split by comma/space
        raw = nums.replace(",", " ").split()
        nums = raw
    try:
        vals = [float(x) for x in nums]
    except Exception:
        return "Invalid numbers."
    if not vals:
        return "Missing numbers."
    try:
        mean = statistics.fmean(vals)
        med = statistics.median(vals)
        return (
            f"count={len(vals)} sum={sum(vals):g} min={min(vals):g} max={max(vals):g} "
            f"mean={mean:g} median={med:g}"
        )
    except Exception as e:
        return f"math_stats error: {e}"


TOOL = {
    "name": "math_stats",
    "description": "Compute basic stats for a list of numbers: count,sum,min,max,mean,median.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "numbers": {"type": "ARRAY", "items": {"type": "NUMBER"}, "description": "Numbers (or string)"},
        },
        "required": ["numbers"],
    },
    "handler": math_stats,
}
