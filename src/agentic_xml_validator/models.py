"""Core data models for validation results."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ValidationCategory(str, Enum):
    XSD = "xsd"
    SEMANTIC = "semantic"
    IO = "io"
    INTERNAL = "internal"


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(slots=True)
class SourceLocation:
    line: int | None = None
    column: int | None = None
    xpath: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "line": self.line,
            "column": self.column,
            "xpath": self.xpath,
        }


@dataclass(slots=True)
class ValidationIssue:
    code: str
    message: str
    category: ValidationCategory
    severity: Severity
    location: SourceLocation = field(default_factory=SourceLocation)
    path: str | None = None
    explanation: str | None = None
    fix_hint: str | None = None
    source: str = "framework"

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "category": self.category.value,
            "severity": self.severity.value,
            "location": self.location.to_dict(),
            "path": self.path,
            "explanation": self.explanation,
            "fix_hint": self.fix_hint,
            "source": self.source,
        }


@dataclass(slots=True)
class ValidationMetadata:
    tool_version: str
    schema_identifier: str | None = None
    document_identifier: str | None = None
    duration_ms: float | None = None
    issue_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "tool_version": self.tool_version,
            "schema_identifier": self.schema_identifier,
            "document_identifier": self.document_identifier,
            "duration_ms": self.duration_ms,
            "issue_count": self.issue_count,
        }


@dataclass(slots=True)
class ValidationReport:
    is_valid: bool
    issues: list[ValidationIssue]
    metadata: ValidationMetadata

    def to_dict(self) -> dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "issues": [issue.to_dict() for issue in self.issues],
            "metadata": self.metadata.to_dict(),
        }


@dataclass(slots=True)
class ValidationOptions:
    fail_fast: bool = False
    max_issues: int | None = None
    include_xpath: bool = False
    stop_on_xsd_error: bool = False
