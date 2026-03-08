"""XML/XSD loading helpers."""

from __future__ import annotations

from pathlib import Path

from lxml import etree

XmlInput = str | bytes | Path


class InputResolutionError(ValueError):
    """Raised when an XML or XSD input cannot be resolved."""


def _looks_like_xml_text(value: str) -> bool:
    stripped = value.lstrip()
    return stripped.startswith("<")


def _resolve_bytes_or_text(source: XmlInput) -> tuple[bytes, Path | None, str | None]:
    if isinstance(source, Path):
        return source.read_bytes(), source, str(source.resolve())

    if isinstance(source, bytes):
        return source, None, None

    if _looks_like_xml_text(source):
        return source.encode("utf-8"), None, None

    path = Path(source)
    if path.exists():
        return path.read_bytes(), path, str(path.resolve())

    raise InputResolutionError(
        f"Input is neither an existing path nor inline XML/XSD content: {source!r}"
    )


def load_xml(source: XmlInput) -> tuple[etree._ElementTree, Path | None, str | None]:
    payload, path, identifier = _resolve_bytes_or_text(source)
    parser = etree.XMLParser(remove_blank_text=False, recover=False)
    root = etree.fromstring(payload, parser=parser)
    return root.getroottree(), path, identifier


def load_xsd(source: XmlInput) -> tuple[etree.XMLSchema, Path | None, str | None]:
    payload, path, identifier = _resolve_bytes_or_text(source)
    parser = etree.XMLParser(remove_blank_text=False, recover=False)
    doc = etree.ElementTree(etree.fromstring(payload, parser=parser))
    return etree.XMLSchema(doc), path, identifier


def build_xpath(tree: etree._ElementTree, element: etree._Element) -> str:
    return tree.getpath(element)
