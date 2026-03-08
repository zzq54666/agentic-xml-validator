"""Validation engine orchestration."""

from __future__ import annotations

from time import perf_counter

from .enrichers.default_xsd_enricher import DefaultXsdIssueEnricher
from .interfaces import (
    IIssueEnricher,
    ISchemaValidator,
    ISemanticValidator,
    IValidationContextFactory,
)
from .models import (
    Severity,
    ValidationCategory,
    ValidationIssue,
    ValidationMetadata,
    ValidationOptions,
    ValidationReport,
)
from .validation.context import ValidationContext
from .validation.xml_loader import InputResolutionError, XmlInput, load_xml, load_xsd
from .validation.xsd_validator import LxmlSchemaValidator

VERSION = "0.1.0"


class ValidationEngine:
    def __init__(
        self,
        schema_validator: ISchemaValidator | None = None,
        enrichers: list[IIssueEnricher] | None = None,
        semantic_validators: list[ISemanticValidator] | None = None,
        context_factory: IValidationContextFactory | None = None,
    ) -> None:
        self._schema_validator = schema_validator or LxmlSchemaValidator()
        self._enrichers = enrichers or [DefaultXsdIssueEnricher()]
        self._semantic_validators = semantic_validators or []
        self._context_factory = context_factory

    def validate(
        self,
        xml_input: XmlInput,
        xsd_input: XmlInput,
        options: ValidationOptions | None = None,
    ) -> ValidationReport:
        options = options or ValidationOptions()
        max_issues = (
            1
            if options.fail_fast and options.max_issues is None
            else options.max_issues
        )
        start = perf_counter()
        try:
            xml_tree, xml_path, document_identifier = load_xml(xml_input)
            xsd_schema, xsd_path, schema_identifier = load_xsd(xsd_input)
        except (InputResolutionError, OSError, ValueError) as exc:
            return self._error_report(
                message=str(exc),
                category=ValidationCategory.IO,
                document_identifier=self._best_identifier(xml_input),
                schema_identifier=self._best_identifier(xsd_input),
                duration_ms=(perf_counter() - start) * 1000,
            )
        except Exception as exc:  # pragma: no cover
            return self._error_report(
                message=str(exc),
                category=ValidationCategory.INTERNAL,
                document_identifier=self._best_identifier(xml_input),
                schema_identifier=self._best_identifier(xsd_input),
                duration_ms=(perf_counter() - start) * 1000,
            )

        context = ValidationContext(
            xml_tree=xml_tree,
            xml_root=xml_tree.getroot(),
            xsd_schema=xsd_schema,
            document_identifier=document_identifier,
            schema_identifier=schema_identifier,
            xml_source_path=xml_path,
            xsd_source_path=xsd_path,
            namespaces={k: v for k, v in (xml_tree.getroot().nsmap or {}).items()},
        )
        if self._context_factory is not None:
            context = self._context_factory.build(context)

        issues = self._schema_validator.validate(context)
        issues = self._limit_issues(issues, max_issues)

        if options.fail_fast and issues:
            for enricher in self._enrichers:
                enricher.enrich(issues, context)
            duration_ms = (perf_counter() - start) * 1000
            metadata = ValidationMetadata(
                tool_version=VERSION,
                schema_identifier=context.schema_identifier,
                document_identifier=context.document_identifier,
                duration_ms=duration_ms,
                issue_count=len(issues),
            )
            return ValidationReport(
                is_valid=not any(issue.severity == Severity.ERROR for issue in issues),
                issues=issues,
                metadata=metadata,
            )

        if not (options.stop_on_xsd_error and issues):
            for validator in self._semantic_validators:
                semantic_issues = validator.validate(context)
                issues.extend(semantic_issues)
                issues = self._limit_issues(issues, max_issues)
                if options.fail_fast and semantic_issues:
                    break

        for enricher in self._enrichers:
            enricher.enrich(issues, context)

        duration_ms = (perf_counter() - start) * 1000
        metadata = ValidationMetadata(
            tool_version=VERSION,
            schema_identifier=context.schema_identifier,
            document_identifier=context.document_identifier,
            duration_ms=duration_ms,
            issue_count=len(issues),
        )
        return ValidationReport(
            is_valid=not any(issue.severity == Severity.ERROR for issue in issues),
            issues=issues,
            metadata=metadata,
        )

    def _limit_issues(
        self, issues: list[ValidationIssue], max_issues: int | None
    ) -> list[ValidationIssue]:
        if max_issues is None:
            return issues
        return issues[:max_issues]

    def _error_report(
        self,
        message: str,
        category: ValidationCategory,
        document_identifier: str | None,
        schema_identifier: str | None,
        duration_ms: float,
    ) -> ValidationReport:
        issue = ValidationIssue(
            code=(
                "INPUT_ERROR" if category == ValidationCategory.IO else "INTERNAL_ERROR"
            ),
            message=message,
            category=category,
            severity=Severity.ERROR,
        )
        metadata = ValidationMetadata(
            tool_version=VERSION,
            schema_identifier=schema_identifier,
            document_identifier=document_identifier,
            duration_ms=duration_ms,
            issue_count=1,
        )
        return ValidationReport(is_valid=False, issues=[issue], metadata=metadata)

    def _best_identifier(self, source: XmlInput) -> str | None:
        if isinstance(source, bytes):
            return None
        return str(source)
