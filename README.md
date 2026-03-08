# agentic-xml-validator

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

`agentic-xml-validator` is a small Python framework for validating XML against XSD and turning low-level schema failures into structured, agent-friendly issues.

It is aimed at workflows where an automated tool or AI agent needs to:
- generate XML
- validate it against an XSD
- inspect stable issue codes and source locations
- apply fix hints or hand the report to another tool

## Agent loop

```mermaid
flowchart LR
    A[LLM generates XML] --> B[agentic-xml-validator validates XML against XSD]
    B --> C{Valid?}
    C -->|yes| D[Return accepted XML]
    C -->|no| E[Structured issues and fix hints]
    E --> F[LLM revises XML]
    F --> B
```

The intended loop is: generate XML, validate it, feed the structured report back into the model, and regenerate until the XML passes or another stopping rule is reached.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

For development:

```bash
python -m pip install -e '.[dev]'
```

## CLI usage

Validate XML against an XSD:

```bash
agentic-xml-validate \
  --xml examples/basic/car.xml \
  --xsd examples/basic/car.xsd \
  --output text
```

JSON output:

```bash
agentic-xml-validate \
  --xml examples/basic/car.xml \
  --xsd examples/basic/car.xsd \
  --output json
```

## Python usage

```python
from agentic_xml_validator.api import validate_xml
from agentic_xml_validator.reporters import JsonReporter

report = validate_xml(
    xml_input="<car><label>ego</label></car>",
    xsd_input="""
    <xs:schema xmlns:xs=\"http://www.w3.org/2001/XMLSchema\">
      <xs:element name=\"car\">
        <xs:complexType>
          <xs:sequence>
            <xs:element name=\"name\" type=\"xs:string\"/>
          </xs:sequence>
        </xs:complexType>
      </xs:element>
    </xs:schema>
    """,
)

print(report.is_valid)
print(JsonReporter().render(report))
```

## Input options

Both the Python API and the engine accept XML and XSD inputs in a few forms:

- `str` path to an existing file
- `pathlib.Path` to an existing file
- inline `str` content that starts with `<`
- raw `bytes`

Examples:

```python
from pathlib import Path

from agentic_xml_validator.api import validate_xml

report_from_paths = validate_xml(
    xml_input="examples/basic/car.xml",
    xsd_input=Path("examples/basic/car.xsd"),
)

report_from_inline = validate_xml(
    xml_input=b"<car id='veh-1'><name>ego</name></car>",
    xsd_input="""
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
    """,
)
```

If a string does not start with `<`, it is treated as a file path. If that path does not exist, the framework returns an input error report instead of raising a raw parser exception through the public API.

## Output model

A report contains:
- `is_valid`
- `issues`
- `metadata`

Each issue contains:
- `code`
- `message`
- `category`
- `severity`
- `location`
- optional `path`, `explanation`, `fix_hint`

This shape is meant to stay stable enough for downstream automation.

## Domain usage

At the lowest level, `lxml` already gives a solid XML parsing and XSD validation. This project adds a layer on top of that for automation-oriented workflows:

- it converts raw `lxml` validation failures into structured `ValidationIssue` objects
- it normalizes unstable backend details into framework-level issue codes such as `XSD_MISSING_CHILD`
- it attaches metadata, fix hints, and explanations that are easier to feed back into an agent or toolchain
- it provides a stable report shape for JSON output, CLI usage, and downstream orchestration

That makes it useful when plain `lxml` output is too backend-shaped for an LLM loop, a repair service, or a larger pipeline.

For domain-specific work, the intended extension path is:

- keep core XML/XSD validation in the framework
- add domain-specific semantic validators for rules that are not expressible in XSD alone
- add a custom context factory when validators need precomputed domain state
- add issue enrichers when a domain needs better explanations or fix hints for known schema errors

Examples of domain extensions:

- OpenSCENARIO-specific semantic checks beyond the schema
- AUTOSAR-specific naming or cross-reference rules
- internal company XML dialect checks that depend on business logic rather than XSD structure

The boundary is important: schema constraints should stay in the XSD validation layer, while domain rules that go beyond schema structure should live in semantic validators.

## Examples

Repo examples:
- [examples/basic/car.xml](examples/basic/car.xml)
- [examples/basic/car.xsd](examples/basic/car.xsd)
- [examples/basic/run_basic_demo.py](examples/basic/run_basic_demo.py)
