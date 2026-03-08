"""Per-run validation context."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from lxml import etree


@dataclass(slots=True)
class ValidationContext:
    xml_tree: etree._ElementTree
    xml_root: etree._Element
    xsd_schema: etree.XMLSchema
    document_identifier: str | None = None
    schema_identifier: str | None = None
    xml_source_path: Path | None = None
    xsd_source_path: Path | None = None
    namespaces: dict[str | None, str] = field(default_factory=dict)
    extension_data: dict[str, Any] = field(default_factory=dict)
