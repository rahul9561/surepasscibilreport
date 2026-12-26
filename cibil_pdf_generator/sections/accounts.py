"""Open and closed credit accounts."""

from .. import codes
from ..utils.formatting import date_text, is_missing, label, money, percent, text
from ..utils.validation import records
from . import payment_history


def is_closed(account) -> bool:
    return not is_missing(account.get("dateClosed"))


def _fields(a) -> list:
    rows = [
        ("Credit Limit", money(a.get("credit_limit"))),
        ("Sanctioned Amount", money(a.get("highCreditAmount"))),
        ("Current Balance", money(a.get("currentBalance"))),
        ("Cash Limit", money(a.get("cash_limit"))),
        ("Amount Overdue", money(a.get("amountOverdue"))),
        ("Rate of Interest", percent(a.get("interest_rate"))),
        ("Repayment Tenure", text(a.get("repaymentTenure"))),
    ]
    # termMonths normally repeats the tenure; print it only when it adds something.
    if text(a.get("termMonths")) not in (text(None), text(a.get("repaymentTenure"))):
        rows.append(("Term (Months)", text(a.get("termMonths"))))
    rows += [
        ("EMI Amount", money(a.get("emiAmount"))),
        ("Payment Frequency", label(a.get("paymentFrequency"), codes.PAYMENT_FREQUENCY)),
        ("Actual Payment Amount", money(a.get("actualPaymentAmount"))),
        ("Date Opened / Disbursed", date_text(a.get("dateOpened"))),
        ("Date Closed", date_text(a.get("dateClosed"))),
        ("Date of Last Payment", date_text(a.get("lastPaymentDate"))),
        ("Date Reported And Certified", date_text(a.get("dateReported"))),
        ("Value of Collateral", money(a.get("collateral_value"))),
    ]
    if "collateral_type" in a:
        rows.append(("Type of Collateral", text(a["collateral_type"])))
    rows += [
        ("Credit Facility Status", text(a.get("creditFacilityStatus"))),
        ("Written-off Amount (Total)", money(a.get("woAmountTotal"))),
        ("Written-off Amount (Principal)", money(a.get("woAmountPrincipal"))),
        ("Settlement Amount", money(a.get("settlementAmount"))),
        ("Account Status", "Closed" if is_closed(a) else "Active"),
    ]
    # Printed only when reported, as in the reference.
    optional = (
        ("Security Status", "securityStatus", text),
        ("Suit Filed Status", "suitFiledStatus", text),
        ("Suit Filed / Wilful Default", "suitFiledWillfulDefaultWrittenOff", text),
        ("Last Paid Amount", "lastPaidAmount", money),
    )
    rows += [(name, fmt(a[key])) for name, key, fmt in optional if not is_missing(a.get(key))]
    return rows


def _account(a) -> dict:
    return {
        "summary": [
            ("Member Name", text(a.get("memberShortName"))),
            ("Account Type", label(a.get("accountType"), codes.LOAN_TYPE)),
            ("Account Number", text(a.get("accountNumber"))),
            ("Ownership", text(a.get("ownershipIndicator"))),
        ],
        "fields": _fields(a),
        "payment": payment_history.build(a),
    }


def build(bureau) -> list:
    accounts = records(bureau, "accounts")
    groups = (
        ("Open Accounts", "open", [a for a in accounts if not is_closed(a)]),
        ("Closed Accounts", "closed", [a for a in accounts if is_closed(a)]),
    )
    return [
        {"title": title, "kind": kind, "accounts": [_account(a) for a in members]}
        for title, kind, members in groups if members
    ]
