from __future__ import annotations

from pathlib import Path

from agentic_xml_validator.api import validate_xml
from agentic_xml_validator.reporters import JsonReporter, TextReporter


def main() -> int:
    example_dir = Path(__file__).resolve().parent
    xml_path = example_dir / "car.xml"
    xsd_path = example_dir / "car.xsd"

    report = validate_xml(xml_path, xsd_path)

    print("XML:", xml_path)
    print("XSD:", xsd_path)
    print("\n--- Text Report ---")
    print(TextReporter().render(report))
    print("\n--- JSON Report ---")
    print(JsonReporter().render(report))
    return 0 if report.is_valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
