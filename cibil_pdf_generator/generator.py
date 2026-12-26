"""JSON -> view model -> HTML -> PDF."""

import json
import logging
import os
import tempfile
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from .config import DOCUMENT_TITLE, TEMPLATES_DIR, Assets
from .sections import (
    account_summary, accounts, credit_score, enquiries, footer, header, payment_history,
    personal_info,
)
from .styles import build_css
from .utils.validation import ReportDataError, unwrap, warn_unmapped_fields

log = logging.getLogger(__name__)

_env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=True,
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
)


def load_json(path) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ReportDataError(f"{path} is not valid JSON: {exc}") from exc


def build_context(payload) -> dict:
    envelope, report, bureau_reports = unwrap(payload)
    views = []
    for bureau in bureau_reports:
        warn_unmapped_fields(bureau)
        views.append({
            "header": header.build(envelope, bureau),
            "score": credit_score.build(report, bureau, personal_info.display_name(report, bureau)),
            "personal": personal_info.build(report, bureau),
            "account_summary": account_summary.build(bureau),
            "account_groups": accounts.build(bureau),
            "enquiries": enquiries.build(bureau),
            "footer": footer.build(envelope, bureau),
        })
    return {"reports": views, "printed": header.printed_at(envelope)}


def render_html(payload, static_dir=None) -> str:
    assets = Assets.load(static_dir)
    context = build_context(payload)
    return _env.get_template("report.html").render(
        title=DOCUMENT_TITLE,
        reports=context["reports"],
        months=payment_history.MONTHS,
        legend=payment_history.LEGEND,
        logo_uri=assets.uri("logo/cibil-logo.svg"),
        css_uri=assets.uri("css/report.css"),
        page_css=build_css(assets, context["printed"]),
    )


def render_pdf(payload, static_dir=None) -> bytes:
    """Render a parsed JSON payload to PDF bytes."""
    html = render_html(payload, static_dir)
    # Imported late: loading Pango is slow and is not needed to validate input.
    from weasyprint import HTML

    return HTML(string=html).write_pdf()


def generate_pdf(source, output_path, static_dir=None) -> Path:
    """Render a report to a PDF file. `source` is a JSON file path or the parsed
    JSON itself. The output is replaced atomically, so a failed run never
    leaves a truncated report behind."""
    payload = load_json(source) if isinstance(source, (str, os.PathLike)) else source
    pdf = render_pdf(payload, static_dir)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=output_path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(pdf)
        os.replace(temp, output_path)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise
    log.info("Wrote %s (%d bytes)", output_path, len(pdf))
    return output_path
