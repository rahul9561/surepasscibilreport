"""CSS that depends on runtime values: fonts, page box, running header/footer.

The visual design itself is static/css/report.css, used unmodified.
"""

from .config import DOCUMENT_TITLE, FOOTER_TEXT

_FONTS = (
    ("Roboto", 400, "Roboto-Regular.ttf"),
    ("Roboto", 500, "Roboto-Medium.ttf"),
    ("Roboto", 700, "Roboto-Bold.ttf"),
    ("Montserrat", 600, "Montserrat-SemiBold.ttf"),
    ("Montserrat", 700, "Montserrat-Bold.ttf"),
    ("Poppins", 700, "Poppins-Bold.ttf"),
)

# Page box measured from the reference PDF (points).
_PAGE = """
@page {
  size: A4;
  margin: 48pt 42.5pt 60pt 42.5pt;
  @top-left { content: "%(printed)s"; %(box)s padding-top: 25.9pt; }
  @top-center { content: "%(title)s"; %(box)s padding-top: 25.9pt; }
  @bottom-left { content: "%(footer)s"; %(box)s padding-top: 20.3pt; }
  @bottom-right { content: counter(page) "/" counter(pages); %(box)s padding-top: 20.3pt; }
}
*, *::before, *::after { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
table.payment-grid { break-inside: avoid; }
.bureau-report + .bureau-report { break-before: page; }
.card--quarters .card-cell { width: 25%%; }
.card--score .card-cell:nth-child(1) { width: 12%%; }
.card--score .card-cell:nth-child(2) { width: 26%%; }
.card + .note { margin-top: 5pt; }
.tint + .card { margin-top: 9pt; }
"""
_BOX = ("font-family: 'Roboto', Arial, sans-serif; font-size: 7.3pt; color: #6b7280; "
        "vertical-align: top; white-space: nowrap;")


def build_css(assets, printed) -> str:
    faces = "".join(
        f"@font-face {{ font-family: '{family}'; font-weight: {weight}; "
        f"src: url('{assets.uri('fonts/' + name)}'); }}\n"
        for family, weight, name in _FONTS
    )
    page = _PAGE % {
        "printed": printed.strftime("%d/%m/%Y %H:%M"),
        "title": DOCUMENT_TITLE,
        "footer": FOOTER_TEXT,
        "box": _BOX,
    }
    return faces + page
