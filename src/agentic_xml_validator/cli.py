"""CLI entry point."""

from __future__ import annotations

import argparse
import sys

from .api import validate_xml
from .models import ValidationOptions
from .reporters import JsonReporter, TextReporter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate XML against XSD")
    parser.add_argument("--xml", required=True, help="Path to XML file or inline XML")
    parser.add_argument("--xsd", required=True, help="Path to XSD file or inline XSD")
    parser.add_argument("--output", choices=["json", "text"], default="text")
    parser.add_argument("--max-issues", type=int, default=None)
    parser.add_argument("--fail-fast", action="store_true")
    parser.add_argument("--stop-on-xsd-error", action="store_true")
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
