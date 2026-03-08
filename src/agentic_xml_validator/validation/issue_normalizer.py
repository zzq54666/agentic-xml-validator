"""Normalize lxml schema validation errors into stable issues."""

from __future__ import annotations

from lxml import etree

from ..models import Severity, SourceLocation, ValidationCategory, ValidationIssue


class LxmlIssueNormalizer:
    """Maps lxml schema error log entries into framework issue objects."""

    _CODE_MAP = {
        "SCHEMAV_ELEMENT_CONTENT": "XSD_ELEMENT_CONTENT",
        "SCHEMAV_CVC_ENUMERATION_VALID": "XSD_INVALID_ENUM",
        "SCHEMAV_CVC_TYPE_3_1_3": "XSD_INVALID_VALUE",
        "SCHEMAV_CVC_COMPLEX_TYPE_4": "XSD_MISSING_ATTRIBUTE",
        "SCHEMAV_CVC_DATATYPE_VALID_1_2_1": "XSD_INVALID_DATATYPE",
    }

    def normalize(
        self, entries: list[etree._LogEntry], include_xpath: bool = False
    ) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        for entry in entries:
            location = SourceLocation(line=entry.line, column=entry.column)
            if include_xpath:
                location.xpath = None

            issues.append(
                ValidationIssue(
                    code=self._map_code(entry),
                    message=entry.message.strip(),
                    category=ValidationCategory.XSD,
                    severity=Severity.ERROR,
                    location=location,
                    source="framework:lxml",
                )
            )
        return issues

    def _map_code(self, entry: etree._LogEntry) -> str:
        type_name = getattr(entry, "type_name", "") or ""
        if type_name in self._CODE_MAP:
            return self._CODE_MAP[type_name]
        if "Missing child element" in entry.message:
            return "XSD_MISSING_CHILD"
        if "attribute" in entry.message and "not allowed" in entry.message:
            return "XSD_UNEXPECTED_ATTRIBUTE"
        return "XSD_VALIDATION_ERROR"
