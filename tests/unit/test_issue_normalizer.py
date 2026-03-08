from __future__ import annotations

from types import SimpleNamespace

from agentic_xml_validator.validation.issue_normalizer import LxmlIssueNormalizer


def test_normalize_maps_known_lxml_error_code():
    entry = SimpleNamespace(
        type_name="SCHEMAV_CVC_COMPLEX_TYPE_4",
        message="Element 'car': The attribute 'id' is required but missing.",
        line=1,
        column=0,
    )

    issues = LxmlIssueNormalizer().normalize([entry])

    assert len(issues) == 1
    assert issues[0].code == "XSD_MISSING_ATTRIBUTE"
    assert issues[0].location.line == 1
    assert issues[0].location.column == 0


def test_normalize_falls_back_to_message_heuristic_for_missing_child():
    entry = SimpleNamespace(
        type_name="UNRECOGNIZED",
        message="Element 'label': Missing child element(s). Expected is ( name ).",
        line=3,
        column=0,
    )

    issues = LxmlIssueNormalizer().normalize([entry])

    assert issues[0].code == "XSD_MISSING_CHILD"


def test_normalize_falls_back_to_generic_code_for_unknown_entry():
    entry = SimpleNamespace(
        type_name="UNRECOGNIZED",
        message="Completely unknown schema failure",
        line=5,
        column=1,
    )

    issues = LxmlIssueNormalizer().normalize([entry], include_xpath=True)

    assert issues[0].code == "XSD_VALIDATION_ERROR"
    assert issues[0].location.xpath is None
