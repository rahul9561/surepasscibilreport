"""Input checking: unwrap the API envelope and spot fields we do not print."""

import logging

log = logging.getLogger(__name__)


class ReportDataError(ValueError):
    """The JSON is not a usable CIBIL Advanced Report."""


# Every bureau field the report knows about, by section. Anything else in the
# JSON is logged by warn_unmapped_fields() so new API fields are noticed.
KNOWN_FIELDS = {
    "": {"control_number", "names", "ids", "telephones", "emails", "employment",
         "scores", "addresses", "accounts", "enquiries", "response"},
    "names": {"index", "name", "birthDate", "gender"},
    "ids": {"index", "idType", "idNumber", "issueDate", "expiryDate", "enquiryEnriched"},
    "telephones": {"index", "telephoneNumber", "telephoneType", "telephoneExtension",
                   "enquiryEnriched"},
    "emails": {"index", "emailID"},
    "employment": {"index", "accountType", "dateReported", "occupationCode", "name", "income",
                   "monthly_annual_income_indicator", "net_gross_income_indicator"},
    "scores": {"score", "scoreName", "scoreCardName", "scoreCardVersion", "scoreDate",
               "reasonCodes"},
    "addresses": {"index", "addressCategory", "dateReported", "line1", "line2", "line3", "line4",
                  "line5", "pinCode", "stateCode", "residence_code", "ownership_code",
                  "enquiryEnriched"},
    "accounts": {"index", "memberShortName", "accountType", "accountNumber", "ownershipIndicator",
                 "credit_limit", "highCreditAmount", "currentBalance", "cash_limit",
                 "amountOverdue", "interest_rate", "repaymentTenure", "termMonths", "emiAmount",
                 "paymentFrequency", "actualPaymentAmount", "dateOpened", "dateClosed",
                 "lastPaymentDate", "dateReported", "collateral_value", "collateral_type",
                 "creditFacilityStatus", "woAmountTotal", "woAmountPrincipal", "settlementAmount",
                 "suitFiledStatus", "suitFiledWillfulDefaultWrittenOff", "paymentStartDate",
                 "paymentEndDate", "paymentHistory", "monthlyPayStatus", "securityStatus",
                 "lastPaidAmount"},
    "enquiries": {"index", "memberShortName", "enquiryDate", "enquiryPurpose", "enquiryAmount"},
}


def records(parent, key) -> list:
    """`parent[key]` as a list of dicts, whatever shape the API sent it in."""
    value = parent.get(key) if isinstance(parent, dict) else None
    if isinstance(value, dict):
        value = [value]
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def mapping(parent, key) -> dict:
    value = parent.get(key) if isinstance(parent, dict) else None
    return value if isinstance(value, dict) else {}


def unwrap(payload) -> tuple:
    """Return (envelope, report, [bureau report, ...]).

    Accepts the full API response, its `data` object, or the bare `report`.
    """
    if not isinstance(payload, dict):
        raise ReportDataError("Expected a JSON object at the top level.")
    if payload.get("success") is False:
        raise ReportDataError(f"The API response is not a success: {payload.get('message')!r}")
    envelope = mapping(payload, "data") or payload
    report = mapping(envelope, "report") or envelope
    bureau = records(report, "credit_report")
    if not bureau or not any(bureau):
        raise ReportDataError("No 'credit_report' data found in the JSON.")
    return envelope, report, bureau


def unmapped_fields(bureau: dict) -> list:
    found = {key for key in bureau if key not in KNOWN_FIELDS[""]}
    for section, known in KNOWN_FIELDS.items():
        for record in records(bureau, section):
            found.update(f"{section}.{key}" for key in record if key not in known)
    return sorted(found)


def warn_unmapped_fields(bureau: dict) -> None:
    for name in unmapped_fields(bureau):  # names only: values are personal data
        log.warning("JSON field %r is not mapped to the report and was not printed", name)
