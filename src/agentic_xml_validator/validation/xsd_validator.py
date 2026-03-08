"""Concrete lxml-backed schema validator."""

from __future__ import annotations

from ..interfaces import ISchemaValidator
from ..models import ValidationIssue
from .context import ValidationContext
from .issue_normalizer import LxmlIssueNormalizer


class LxmlSchemaValidator(ISchemaValidator):
    def __init__(
        self, normalizer: LxmlIssueNormalizer | None = None, include_xpath: bool = False
    ) -> None:
        self._normalizer = normalizer or LxmlIssueNormalizer()
        self._include_xpath = include_xpath

    def validate(self, context: ValidationContext) -> list[ValidationIssue]:
        is_valid = context.xsd_schema.validate(context.xml_tree)
        if is_valid:
            return []
        return self._normalizer.normalize(
            list(context.xsd_schema.error_log),
            include_xpath=self._include_xpath,
        )
