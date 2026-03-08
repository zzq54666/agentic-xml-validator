"""Basic fix hints for common XSD issues."""

from __future__ import annotations

from ..interfaces import IIssueEnricher
from ..models import ValidationIssue
from ..validation.context import ValidationContext


class DefaultXsdIssueEnricher(IIssueEnricher):
    def enrich(self, issues: list[ValidationIssue], context: ValidationContext) -> None:
        for issue in issues:
            if issue.fix_hint:
                continue
            if issue.code == "XSD_MISSING_CHILD":
                issue.fix_hint = (
                    "Add the required child element indicated by the schema error."
                )
                issue.explanation = (
                    "The XML element is missing a required nested element "
                    "for the current content model."
                )
            elif issue.code == "XSD_INVALID_ENUM":
                issue.fix_hint = (
                    "Replace the value with one of the allowed enumeration "
                    "values defined in the XSD."
                )
                issue.explanation = (
                    "The value is not part of the schema's allowed set of literals."
                )
            elif issue.code == "XSD_MISSING_ATTRIBUTE":
                issue.fix_hint = (
                    "Add the required attribute with a value that matches the XSD type."
                )
                issue.explanation = (
                    "The schema requires an attribute that is absent from this element."
                )
            elif issue.code.startswith("XSD_"):
                issue.fix_hint = (
                    "Adjust the XML so it matches the XSD structure and "
                    "value constraints."
                )
