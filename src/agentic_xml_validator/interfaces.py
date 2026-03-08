"""Extension interfaces for schema, semantic, and reporting components."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from .models import ValidationIssue, ValidationReport

if TYPE_CHECKING:
    from .validation.context import ValidationContext


class ISchemaValidator(ABC):
    @abstractmethod
    def validate(self, context: ValidationContext) -> list[ValidationIssue]:
        raise NotImplementedError


class IIssueEnricher(ABC):
    @abstractmethod
    def enrich(self, issues: list[ValidationIssue], context: ValidationContext) -> None:
        raise NotImplementedError


class ISemanticValidator(ABC):
    @abstractmethod
    def validate(self, context: ValidationContext) -> list[ValidationIssue]:
        raise NotImplementedError


class IReporter(ABC):
    @abstractmethod
    def render(self, report: ValidationReport) -> str:
        raise NotImplementedError


class IValidationContextFactory(ABC):
    @abstractmethod
    def build(self, context: ValidationContext) -> ValidationContext:
        raise NotImplementedError
