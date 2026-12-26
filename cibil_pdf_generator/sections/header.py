"""Logo, title, control number, and the running page header."""

from datetime import datetime

from ..utils.formatting import date_text, parse_date, parse_datetime, text
from ..utils.validation import records


def report_date(envelope, bureau):
    for score in records(bureau, "scores"):
        found = parse_date(score.get("scoreDate"))
        if found:
            return found
    stamp = parse_datetime(envelope.get("created_at"))
    return stamp.date() if stamp else None


def printed_at(envelope) -> datetime:
    return parse_datetime(envelope.get("created_at")) or datetime.now()


def build(envelope, bureau) -> dict:
    return {
        "control_number": text(bureau.get("control_number")),
        "date": date_text(report_date(envelope, bureau)),
    }
