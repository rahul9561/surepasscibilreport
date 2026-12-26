"""End-of-report disclaimer."""

from .header import printed_at, report_date


def build(envelope, bureau) -> dict:
    return {"year": (report_date(envelope, bureau) or printed_at(envelope)).year}
