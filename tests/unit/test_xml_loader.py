from __future__ import annotations

from pathlib import Path

import pytest

from agentic_xml_validator.validation.xml_loader import (
    InputResolutionError,
    load_xml,
    load_xsd,
)


def test_load_xml_supports_inline_text(valid_xml):
    tree, path, identifier = load_xml(valid_xml)

    assert tree.getroot().tag == "car"
    assert path is None
    assert identifier is None


def test_load_xml_supports_path_input(tmp_path: Path, valid_xml):
    xml_path = tmp_path / "car.xml"
    xml_path.write_text(valid_xml, encoding="utf-8")

    tree, path, identifier = load_xml(xml_path)

    assert tree.getroot().tag == "car"
    assert path == xml_path
    assert identifier == str(xml_path.resolve())


def test_load_xsd_supports_existing_string_path(tmp_path: Path, valid_xsd):
    xsd_path = tmp_path / "car.xsd"
    xsd_path.write_text(valid_xsd, encoding="utf-8")

    schema, path, identifier = load_xsd(str(xsd_path))

    assert schema is not None
    assert path == xsd_path
    assert identifier == str(xsd_path.resolve())


def test_load_xml_rejects_missing_path():
    with pytest.raises(InputResolutionError):
        load_xml("missing.xml")


def test_load_xml_wraps_invalid_inline_xml_as_input_error():
    with pytest.raises(InputResolutionError, match="Failed to parse XML input"):
        load_xml("<car>")


def test_load_xsd_wraps_invalid_schema_as_input_error():
    invalid_xsd = """\
<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
  <xs:element name="car" type="unknownType"/>
</xs:schema>
"""

    with pytest.raises(InputResolutionError, match="Failed to compile XSD schema"):
        load_xsd(invalid_xsd)


def test_load_xml_rejects_directory_input(tmp_path: Path):
    with pytest.raises(InputResolutionError, match="Expected a file"):
        load_xml(tmp_path)
