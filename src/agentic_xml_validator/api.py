"""Convenience API."""

from __future__ import annotations

from .engine import ValidationEngine
from .models import ValidationOptions, ValidationReport
from .validation.xml_loader import XmlInput


def validate_xml(
    xml_input: XmlInput,
    xsd_input: XmlInput,
    options: ValidationOptions | None = None,
) -> ValidationReport:
    engine = ValidationEngine()
    return engine.validate(xml_input=xml_input, xsd_input=xsd_input, options=options)
