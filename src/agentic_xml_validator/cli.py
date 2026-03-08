"""CLI entry point."""

from __future__ import annotations

import argparse
import sys

from .api import validate_xml
from .models import ValidationOptions
from .reporters import JsonReporter, TextReporter


def _positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("--max-issues must be greater than 0")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate XML against XSD")
    parser.add_argument(
        "--xml",
        required=True,
        help="Path to an XML file or inline XML content",
    )
    parser.add_argument(
        "--xsd",
        required=True,
        help="Path to an XSD file or inline XSD content",
    )
    parser.add_argument("--output", choices=["json", "text"], default="text")
    parser.add_argument("--max-issues", type=_positive_int, default=None)
    parser.add_argument(
        "--fail-fast",
        action="store_true",
        help="Stop validation after the first reported issue",
    )
    parser.add_argument(
        "--stop-on-xsd-error",
        action="store_true",
        help="Skip semantic validators when XSD validation reports any issue",
    )
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    options = ValidationOptions(
        fail_fast=args.fail_fast,
        max_issues=args.max_issues,
        stop_on_xsd_error=args.stop_on_xsd_error,
    )
    report = validate_xml(args.xml, args.xsd, options=options)
    reporter = JsonReporter() if args.output == "json" else TextReporter()
    print(reporter.render(report))
    return 0 if report.is_valid else 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
