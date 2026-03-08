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

## Current scope

The repo currently provides:
- `lxml`-backed XML and XSD loading
- XSD validation through `lxml.etree.XMLSchema`
- normalized `ValidationIssue` and `ValidationReport` models
- JSON and text reporters
- issue enrichers for common XSD failures
- a thin CLI
- extension seams for semantic validators and domain-specific context factories

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

For development:

```bash
pip install -e .[dev]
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

## Examples

Repo examples:
- [examples/basic/car.xml](examples/basic/car.xml)
- [examples/basic/car.xsd](examples/basic/car.xsd)
- [examples/basic/run_basic_demo.py](examples/basic/run_basic_demo.py)

## Testing

Run the test suite:

```bash
pytest
```

The test suite is split by scope:
- `tests/unit` for focused module behavior
- `tests/integration` for API, engine, and CLI flows

Run formatting and lint checks locally:

```bash
black --check src tests
flake8 src tests
```
