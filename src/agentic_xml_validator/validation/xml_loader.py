"""XML/XSD loading helpers."""

from __future__ import annotations

from os import PathLike
from pathlib import Path

from lxml import etree

XmlInput = str | bytes | PathLike[str]


class InputResolutionError(ValueError):
    """Raised when an XML or XSD input cannot be resolved."""


def _looks_like_xml_text(value: str) -> bool:
    stripped = value.lstrip()
    return stripped.startswith("<")


def _resolve_bytes_or_text(source: XmlInput) -> tuple[bytes, Path | None, str | None]:
    if isinstance(source, PathLike) and not isinstance(source, str):
        path = Path(source)
        return _read_path(path)

    if isinstance(source, bytes):
        return source, None, None

    if _looks_like_xml_text(source):
        return source.encode("utf-8"), None, None

    path = Path(source)
    if path.exists():
        return _read_path(path)

    raise InputResolutionError(
        f"Input is neither an existing path nor inline XML/XSD content: {source!r}"
    )


def _read_path(path: Path) -> tuple[bytes, Path, str]:
    if path.is_dir():
        raise InputResolutionError(f"Expected a file but received a directory: {path}")
    return path.read_bytes(), path, str(path.resolve())


def load_xml(source: XmlInput) -> tuple[etree._ElementTree, Path | None, str | None]:
    payload, path, identifier = _resolve_bytes_or_text(source)
    parser = etree.XMLParser(remove_blank_text=False, recover=False)
    try:
        root = etree.fromstring(payload, parser=parser)
    except etree.XMLSyntaxError as exc:
        raise InputResolutionError(f"Failed to parse XML input: {exc}") from exc
    return root.getroottree(), path, identifier


def load_xsd(source: XmlInput) -> tuple[etree.XMLSchema, Path | None, str | None]:
    payload, path, identifier = _resolve_bytes_or_text(source)
    parser = etree.XMLParser(remove_blank_text=False, recover=False)
    try:
        doc = etree.ElementTree(etree.fromstring(payload, parser=parser))
    except etree.XMLSyntaxError as exc:
        raise InputResolutionError(f"Failed to parse XSD input: {exc}") from exc

    try:
        return etree.XMLSchema(doc), path, identifier
    except etree.XMLSchemaParseError as exc:
        raise InputResolutionError(f"Failed to compile XSD schema: {exc}") from exc


def build_xpath(tree: etree._ElementTree, element: etree._Element) -> str:
    return tree.getpath(element)
