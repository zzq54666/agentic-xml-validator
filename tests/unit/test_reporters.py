from __future__ import annotations

from agentic_xml_validator.models import (
    Severity,
    SourceLocation,
    ValidationCategory,
    ValidationIssue,
    ValidationMetadata,
    ValidationReport,
)
from agentic_xml_validator.reporters import JsonReporter, TextReporter


def build_report() -> ValidationReport:
    issue = ValidationIssue(
        code="XSD_MISSING_CHILD",
        message="Element 'label': This element is not expected.",
        category=ValidationCategory.XSD,
        severity=Severity.ERROR,
        location=SourceLocation(line=2, column=0),
        fix_hint="Replace <label> with the required <name> element.",
    )
    metadata = ValidationMetadata(
        tool_version="0.1.0",
        schema_identifier="car.xsd",
        document_identifier="car.xml",
        duration_ms=1.5,
        issue_count=1,
    )
    return ValidationReport(is_valid=False, issues=[issue], metadata=metadata)


def test_json_reporter_has_stable_shape():
    rendered = JsonReporter().render(build_report())

    assert '"is_valid": false' in rendered
    assert '"issues"' in rendered
    assert '"metadata"' in rendered
    assert '"code": "XSD_MISSING_CHILD"' in rendered


def test_text_reporter_renders_location_and_fix_hint():
    rendered = TextReporter().render(build_report())

    assert "valid: false" in rendered
    assert "issues: 1" in rendered
    assert "[XSD_MISSING_CHILD]" in rendered
    assert "(line=2, col=0)" in rendered
    assert "fix: Replace <label> with the required <name> element." in rendered
