"""Command line: python -m cibil_pdf_generator input.json -o report.pdf"""

import argparse
import logging
import sys
from pathlib import Path

from .generator import generate_pdf
from .utils.validation import ReportDataError


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cibil_pdf_generator",
        description="Generate a CIBIL Advanced Report PDF from its JSON response.",
    )
    parser.add_argument("input", nargs="+", type=Path, help="JSON file(s), one customer each")
    parser.add_argument("-o", "--output", type=Path, required=True,
                        help="output PDF; a directory when several inputs are given")
    parser.add_argument("--static-dir", type=Path, help="folder holding css/, fonts/ and logo/")
    parser.add_argument("-v", "--verbose", action="store_true", help="show progress details")
    return parser


def main(argv=None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    logging.basicConfig(format="%(levelname)s: %(message)s")
    logging.getLogger("cibil_pdf_generator").setLevel(
        logging.INFO if args.verbose else logging.WARNING)

    if len(args.input) > 1 or args.output.is_dir():
        jobs = [(path, args.output / f"{path.stem}.pdf") for path in args.input]
        if len({output for _, output in jobs}) < len(jobs):
            parser.error("input files must have different names")
    else:
        jobs = [(args.input[0], args.output)]

    failed = 0
    for source, target in jobs:
        try:
            print(f"Generated {generate_pdf(source, target, args.static_dir)}")
        except (ReportDataError, OSError) as exc:
            print(f"error: {source}: {exc}", file=sys.stderr)
            failed += 1
    return 1 if failed else 0
