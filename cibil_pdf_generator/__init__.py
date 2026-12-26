"""JSON-to-PDF generator for CIBIL Advanced Reports."""

from .generator import generate_pdf, render_html, render_pdf
from .utils.validation import ReportDataError

__version__ = "1.0.0"
__all__ = ["generate_pdf", "render_html", "render_pdf", "ReportDataError", "__version__"]
