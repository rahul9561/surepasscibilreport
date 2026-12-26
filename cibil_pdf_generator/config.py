"""Paths and fixed report wording. Nothing customer-specific lives here."""

import os
from dataclasses import dataclass
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = PACKAGE_DIR / "templates"
STATIC_ENV_VAR = "CIBIL_PDF_STATIC_DIR"

DOCUMENT_TITLE = "CIBIL Report"
FOOTER_TEXT = "TransUnion CIBIL report"

SCORE_MIN = 300
SCORE_MAX = 900


def default_static_dir() -> Path:
    """The override, else the copy bundled in an installed package, else the
    project's own static/ folder when running from a source checkout."""
    if os.environ.get(STATIC_ENV_VAR):
        return Path(os.environ[STATIC_ENV_VAR])
    bundled = PACKAGE_DIR / "static"
    return bundled if bundled.is_dir() else PACKAGE_DIR.parent / "static"


@dataclass(frozen=True)
class Assets:
    """The static files the report needs, checked up front so that a missing
    font or logo is an error rather than a silently different-looking PDF."""

    static_dir: Path

    REQUIRED = (
        "css/report.css",
        "logo/cibil-logo.svg",
        "fonts/Roboto-Regular.ttf",
        "fonts/Roboto-Medium.ttf",
        "fonts/Roboto-Bold.ttf",
        "fonts/Montserrat-SemiBold.ttf",
        "fonts/Montserrat-Bold.ttf",
        "fonts/Poppins-Bold.ttf",
    )

    @classmethod
    def load(cls, static_dir=None) -> "Assets":
        root = Path(static_dir or default_static_dir()).resolve()
        missing = [name for name in cls.REQUIRED if not (root / name).is_file()]
        if missing:
            raise FileNotFoundError(f"Missing static assets in {root}: {', '.join(missing)}")
        return cls(root)

    def path(self, name: str) -> Path:
        return self.static_dir / name

    def uri(self, name: str) -> str:
        return self.path(name).as_uri()
