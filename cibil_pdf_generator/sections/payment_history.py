"""Month-by-month payment status (days past due / asset classification)."""

import logging

from ..utils.formatting import date_text, is_missing, parse_date, text
from ..utils.validation import records

log = logging.getLogger(__name__)

MONTHS = ("Dec", "Nov", "Oct", "Sep", "Aug", "Jul", "Jun", "May", "Apr", "Mar", "Feb", "Jan")
LEGEND = (
    ("STD: Standard", "SUB: Substandard"),
    ("DBT: Doubtful", "LSS: Loss"),
    ("SMA: Special Mention Account", "XXX: Not Reported"),
    ("###: Number of days past due", ""),
)


def _from_list(account) -> dict:
    months = {}
    for entry in records(account, "monthlyPayStatus"):
        when = parse_date(entry.get("date"))
        if when is None:
            log.warning("Skipped a monthlyPayStatus entry without a readable date")
            continue
        months.setdefault((when.year, when.month), text(entry.get("status")))
    return months


def _from_string(account) -> dict:
    """Decode `paymentHistory`: three characters a month, latest month first."""
    raw = account.get("paymentHistory")
    ends = [parse_date(account.get(k)) for k in ("paymentStartDate", "paymentEndDate")]
    if is_missing(raw) or not any(ends):
        return {}
    latest = max(d for d in ends if d)
    position = latest.year * 12 + latest.month - 1
    raw, months = str(raw).strip(), {}
    for start in range(0, len(raw) - 2, 3):
        code = raw[start:start + 3]
        year, month = divmod(position - start // 3, 12)
        months[(year, month + 1)] = str(int(code)) if code.isdigit() else code
    return months


def build(account) -> dict:
    months = _from_list(account) or _from_string(account)
    return {
        "dates": [[
            ("Payment Start Date", date_text(account.get("paymentStartDate"))),
            ("Payment End Date", date_text(account.get("paymentEndDate"))),
        ]],
        "years": [
            (year, [months.get((year, month), "") for month in range(12, 0, -1)])
            for year in sorted({y for y, _ in months}, reverse=True)
        ],
    }
