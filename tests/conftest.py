from __future__ import annotations

import pytest


@pytest.fixture
def valid_xsd() -> str:
    return """\
<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
  <xs:element name="car">
    <xs:complexType>
      <xs:sequence>
        <xs:element name="name" type="xs:string"/>
      </xs:sequence>
      <xs:attribute name="id" type="xs:string" use="required"/>
    </xs:complexType>
  </xs:element>
</xs:schema>
"""


@pytest.fixture
def valid_xml() -> str:
    return """\
<car id="veh-1">
  <name>ego</name>
</car>
"""


@pytest.fixture
def invalid_xml() -> str:
    return """\
<car>
  <label>ego</label>
</car>
"""
