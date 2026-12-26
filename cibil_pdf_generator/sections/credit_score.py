"""Score gauge, greeting and score details."""

import math

from ..config import SCORE_MAX, SCORE_MIN
from ..utils.formatting import DASH, date_text, is_missing, text, to_decimal
from ..utils.validation import records

# Gauge geometry in points, measured from the reference PDF.
CX, CY, R_OUTER, R_INNER, NEEDLE = 86.6, 54.3, 54.8, 32.9, 44.8
BANDS = (
    (300, 580, "#d82f24"),
    (580, 670, "#f9a824"),
    (670, 740, "#7cb342"),
    (740, 800, "#42a046"),
    (800, 900, "#1d8e3d"),
)


def _point(score, radius):
    angle = math.pi * (1 - (score - SCORE_MIN) / (SCORE_MAX - SCORE_MIN))
    return f"{CX + radius * math.cos(angle):.2f} {CY - radius * math.sin(angle):.2f}"


def gauge(score) -> dict:
    bands = [
        {
            "colour": colour,
            "path": f"M{_point(lo, R_OUTER)} A{R_OUTER} {R_OUTER} 0 0 1 {_point(hi, R_OUTER)} "
                    f"L{_point(hi, R_INNER)} A{R_INNER} {R_INNER} 0 0 0 {_point(lo, R_INNER)} Z",
        }
        for lo, hi, colour in BANDS
    ]
    number = to_decimal(score)
    in_range = number is not None and SCORE_MIN <= number <= SCORE_MAX
    needle = f"M{CX} {CY} L{_point(float(number), NEEDLE)}" if in_range else None
    return {"bands": bands, "needle": needle, "cx": CX, "cy": CY}


def score_text(value) -> str:
    """CIBIL sends -1 (also written 000-1) for "no history", printed as NH."""
    raw = str(value).strip() if value is not None else ""
    if raw == "000-1" or to_decimal(raw) == -1:
        return "NH"
    return text(value)


def build(report, bureau, name) -> dict:
    scores = records(bureau, "scores")
    main = scores[0] if scores else {}
    raw = main.get("score")
    if raw is None or raw == "":
        raw = report.get("credit_score")

    details = []
    for score in scores:
        codes = [text(c.get("reasonCodeValue")) for c in records(score, "reasonCodes")]
        if not codes and all(is_missing(score.get(k)) for k in
                             ("scoreName", "scoreCardName", "scoreCardVersion")):
            continue
        details.append([
            ("Score", score_text(score.get("score"))),
            ("Score Name", text(score.get("scoreName"))),
            ("Score Card (Version)", _card(score)),
            ("Score Date", date_text(score.get("scoreDate"))),
            ("Score Factors (Reason Codes)", ", ".join(codes) or DASH),
        ])
    return {
        "name": name,
        "score": score_text(raw),
        "gauge": gauge(raw),
        "min": SCORE_MIN,
        "max": SCORE_MAX,
        "details": details,
    }


def _card(score) -> str:
    card, version = text(score.get("scoreCardName")), score.get("scoreCardVersion")
    return card if is_missing(version) else f"{card} ({text(version)})"
