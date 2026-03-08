from __future__ import annotations

from agentic_xml_validator.api import validate_xml
from agentic_xml_validator.cli import main
from agentic_xml_validator.engine import ValidationEngine
from agentic_xml_validator.interfaces import (
    IValidationContextFactory,
    ISemanticValidator,
)
from agentic_xml_validator.models import (
    Severity,
    SourceLocation,
    ValidationCategory,
    ValidationIssue,
    ValidationOptions,
)


class FailIfCalledValidator(ISemanticValidator):
    def validate(self, context):
        raise AssertionError("semantic validator should not have been called")


class ContextAwareValidator(ISemanticValidator):
    def validate(self, context):
        if context.extension_data.get("from_factory"):
            return [
                ValidationIssue(
                    code="SEM_CONTEXT_FACTORY_USED",
                    message="Context factory data reached semantic validation.",
                    category=ValidationCategory.SEMANTIC,
                    severity=Severity.INFO,
                    location=SourceLocation(),
                    source="test",
                )
            ]
        return []


class MarkerContextFactory(IValidationContextFactory):
    def build(self, context):
        context.extension_data["from_factory"] = True
        return context


def test_validate_xml_valid_case(valid_xml, valid_xsd):
    report = validate_xml(valid_xml, valid_xsd)

    assert report.is_valid is True
    assert report.issues == []
    assert report.metadata.issue_count == 0


def test_validate_xml_invalid_case_has_structured_issue_and_hint(invalid_xml, valid_xsd):
    report = validate_xml(invalid_xml, valid_xsd)

    assert report.is_valid is False
    assert len(report.issues) >= 1
    assert report.issues[0].code.startswith("XSD_")
    assert report.issues[0].fix_hint is not None


def test_validate_xml_missing_path_returns_input_issue(valid_xsd):
    report = validate_xml("missing.xml", valid_xsd)

    assert report.is_valid is False
    assert report.issues[0].code == "INPUT_ERROR"
    assert report.issues[0].category == ValidationCategory.IO


def test_validate_xml_supports_bytes_input(valid_xml, valid_xsd):
    report = validate_xml(valid_xml.encode("utf-8"), valid_xsd.encode("utf-8"))

    assert report.is_valid is True
    assert report.metadata.document_identifier is None
    assert report.metadata.schema_identifier is None


def test_fail_fast_skips_semantic_validation_when_xsd_fails(invalid_xml, valid_xsd):
    engine = ValidationEngine(semantic_validators=[FailIfCalledValidator()])

    report = engine.validate(invalid_xml, valid_xsd, ValidationOptions(fail_fast=True))

    assert report.is_valid is False
    assert any(issue.category == ValidationCategory.XSD for issue in report.issues)


def test_stop_on_xsd_error_skips_semantic_validation_when_xsd_fails(
    invalid_xml, valid_xsd
):
    engine = ValidationEngine(semantic_validators=[FailIfCalledValidator()])

    report = engine.validate(
        invalid_xml,
        valid_xsd,
        ValidationOptions(stop_on_xsd_error=True),
    )

    assert report.is_valid is False
    assert any(issue.category == ValidationCategory.XSD for issue in report.issues)


def test_context_factory_is_applied_before_semantic_validation(valid_xml, valid_xsd):
    engine = ValidationEngine(
        semantic_validators=[ContextAwareValidator()],
        context_factory=MarkerContextFactory(),
    )

    report = engine.validate(valid_xml, valid_xsd)

    assert report.is_valid is True
    assert any(issue.code == "SEM_CONTEXT_FACTORY_USED" for issue in report.issues)


def test_cli_main_returns_non_zero_for_invalid_input(invalid_xml, valid_xsd):
    exit_code = main(["--xml", invalid_xml, "--xsd", valid_xsd, "--output", "json"])

    assert exit_code == 1
