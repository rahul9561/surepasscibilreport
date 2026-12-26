"""Personal, identification, address, contact, email and employment details."""

from .. import codes
from ..utils.formatting import DASH, date_text, is_missing, label, money, split_camel, text, title_text
from ..utils.validation import records

ENRICHED_NOTE = "(e) indicates a value added to the report from an enquiry made by a lender."


def display_name(report, bureau) -> str:
    """The name the bureau holds, else the name the report was requested for."""
    for record in records(bureau, "names"):
        if not is_missing(record.get("name")):
            return text(record["name"])
    return text(report.get("name"))


def _mark(shown, record) -> str:
    enriched = str(record.get("enquiryEnriched") or "").strip().upper() == "Y"
    return f"{shown} (e)" if enriched else shown


def _names(report, bureau):
    rows = records(bureau, "names") or [{"name": report.get("name"), "gender": report.get("gender")}]
    return [[
        ("Name", text(r.get("name"))),
        ("Date Of Birth", date_text(r.get("birthDate"))),
        ("Gender", title_text(r.get("gender"))),
    ] for r in rows]


def _id_type(value) -> str:
    return codes.ID_TYPE.get(text(value)) or split_camel(value)


def _ids(bureau):
    return [[
        ("Identification Type", _id_type(r.get("idType"))),
        ("ID Number", _mark(text(r.get("idNumber")), r)),
        ("Issue Date", date_text(r.get("issueDate"))),
        ("Expiry Date", date_text(r.get("expiryDate"))),
    ] for r in records(bureau, "ids")]


def _address(record) -> str:
    parts = [record.get(f"line{n}") for n in range(1, 6)] + [record.get("pinCode")]
    shown = [text(p) for p in parts if not is_missing(p)]
    if not is_missing(record.get("stateCode")):
        shown.append(label(record["stateCode"], codes.STATE))
    return " ".join(shown) or DASH


def _residence(record) -> str:
    found = [label(record.get(k), codes.RESIDENCE_CODE) for k in ("residence_code", "ownership_code")]
    return " / ".join(dict.fromkeys(v for v in found if v != DASH)) or DASH


def _addresses(bureau):
    return [[
        ("Address", _mark(_address(r), r)),
        ("Category", label(r.get("addressCategory"), codes.ADDRESS_CATEGORY)),
        ("Residence Code", _residence(r)),
        ("Date Reported", date_text(r.get("dateReported"))),
    ] for r in records(bureau, "addresses")]


def _telephones(bureau):
    return [[
        ("Telephone Number Type", label(r.get("telephoneType"), codes.TELEPHONE_TYPE)),
        ("Telephone Number", _mark(text(r.get("telephoneNumber")), r)),
        ("Telephone Extension", text(r.get("telephoneExtension"))),
    ] for r in records(bureau, "telephones")]


def _employment(bureau):
    rows = []
    for r in records(bureau, "employment"):
        rows.append([
            ("Account Type", label(r.get("accountType"), codes.LOAN_TYPE)),
            ("Date Reported", date_text(r.get("dateReported"))),
            ("Occupation", text(r.get("occupationCode"))),
            ("Income", money(r.get("income"))),
        ])
        employer = None if is_missing(r.get("name")) else ("Employer Name", text(r["name"]))
        rows.append([
            ("Monthly / Annual Income Indicator", text(r.get("monthly_annual_income_indicator"))),
            ("Net / Gross Income Indicator", text(r.get("net_gross_income_indicator"))),
            employer,
            None,
        ])
    return rows


def build(report, bureau) -> dict:
    contacts = records(bureau, "telephones") + records(bureau, "addresses") + records(bureau, "ids")
    enriched = any(_mark("", r) for r in contacts)
    return {
        "names": _names(report, bureau),
        "ids": _ids(bureau),
        "addresses": _addresses(bureau),
        "telephones": _telephones(bureau),
        "emails": [[("Email ID", text(r.get("emailID")))] for r in records(bureau, "emails")],
        "employment": _employment(bureau),
        "enriched_note": ENRICHED_NOTE if enriched else None,
    }
