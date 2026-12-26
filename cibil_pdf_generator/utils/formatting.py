"""Turning raw JSON values into the strings printed on the report."""

import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

DASH = "-"
_MISSING_TEXT = {"", "-", "na", "n/a", "null", "none"}
_DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y%m%d")


def to_decimal(value):
    try:
        number = Decimal(str(value).replace(",", "").strip())
    except InvalidOperation:
        return None
    return number if number.is_finite() else None


def is_missing(value) -> bool:
    """True for null/blank/NA and for the bureau's -1 "not reported" marker."""
    if value is None:
        return True
    text = str(value).strip()
    return text.lower() in _MISSING_TEXT or to_decimal(text) == -1


def text(value) -> str:
    return DASH if is_missing(value) else " ".join(str(value).split())


def label(value, table) -> str:
    """Look a code up in `table`; unknown codes and plain text pass through."""
    shown = text(value)
    return table.get(shown, shown)


def title_text(value) -> str:
    return text(value).capitalize()


def _plain(number: Decimal) -> str:
    shown = format(number, "f")
    return shown.rstrip("0").rstrip(".") if "." in shown else shown


def money(value) -> str:
    """Rupees with Indian digit grouping: 2578344 -> ₹25,78,344."""
    if is_missing(value):
        return DASH
    number = to_decimal(value)
    if number is None:
        return text(value)
    whole, _, fraction = _plain(abs(number)).partition(".")
    head, tail = whole[:-3], whole[-3:]
    if head:
        head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head)
        tail = f"{head},{tail}"
    sign = "-" if number < 0 else ""
    return f"{sign}₹{tail}{'.' + fraction.ljust(2, '0') if fraction else ''}"


def percent(value) -> str:
    if is_missing(value):
        return DASH
    number = to_decimal(value)
    return text(value) if number is None else f"{_plain(number)}%"


def parse_date(value):
    if is_missing(value):
        return None
    raw = str(value).strip()
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            pass
    stamp = parse_datetime(raw)
    return stamp.date() if stamp else None


def parse_datetime(value):
    if is_missing(value):
        return None
    raw = str(value).strip()
    # Python 3.10 accepts neither "Z" nor fractions other than 3 or 6 digits.
    raw = re.sub(r"\.(\d+)", lambda m: "." + m.group(1)[:6].ljust(6, "0"), raw)
    try:
        return datetime.fromisoformat(re.sub(r"Z$", "+00:00", raw))
    except ValueError:
        return None


def date_text(value) -> str:
    """dd/mm/yyyy; a date in an unknown format is printed as received."""
    parsed = value if isinstance(value, date) else parse_date(value)
    return parsed.strftime("%d/%m/%Y") if parsed else text(value)


def split_camel(value) -> str:
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text(value))
