"""Enquiries made by lenders."""

from .. import codes
from ..utils.formatting import date_text, label, money, text
from ..utils.validation import records
from .account_summary import summary_block


def _summary(bureau) -> list:
    s = summary_block(bureau, "inquirySummary")
    if not s:
        return []
    return [[
        ("Total Enquiries", text(s.get("totalInquiry"))),
        ("Past 30 Days", text(s.get("inquiryPast30Days"))),
        ("Past 12 Months", text(s.get("inquiryPast12Months"))),
        ("Past 24 Months", text(s.get("inquiryPast24Months"))),
        ("Recent Enquiry Date", date_text(s.get("recentInquiryDate"))),
    ]]


def build(bureau) -> dict:
    return {
        "summary": _summary(bureau),
        "rows": [[
            ("Member Name", text(r.get("memberShortName"))),
            ("Date Of Enquiry", date_text(r.get("enquiryDate"))),
            ("Enquiry Purpose", label(r.get("enquiryPurpose"), codes.LOAN_TYPE)),
            ("Enquiry Amount", money(r.get("enquiryAmount"))),
        ] for r in records(bureau, "enquiries")],
    }
