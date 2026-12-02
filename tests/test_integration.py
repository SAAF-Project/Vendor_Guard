import csv
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from docx import Document
from openpyxl import load_workbook


PROFILE_RESPONSE = {
    "name": "TestVendor B.V.",
    "sector": "Finance",
    "services": ["Cloud backup"],
    "processes_personal_data": True,
    "is_ai_system": False,
    "is_dutch_government_vendor": False,
    "applicable_frameworks": ["ISO 27001", "NIS2", "CBW", "DORA"],
}

SECURITY_FINDINGS = [
    {
        "framework": "ISO 27001",
        "control_id": "A.8.8",
        "control_name": "Patch management",
        "status": "Partial",
        "severity": "Medium",
        "evidence": "Monthly patching only.",
        "recommendation": "Add critical patch SLA.",
    }
]

RESILIENCE_FINDINGS = [
    {
        "framework": "DORA",
        "control_id": "Art.9",
        "control_name": "ICT risk management",
        "status": "Compliant",
        "severity": "Info",
        "evidence": "Framework documented.",
        "recommendation": "No action required.",
    }
]


def make_mock_response(data):
    mock_msg = MagicMock()
    mock_msg.stop_reason = "end_turn"
    mock_msg.content = [MagicMock(type="text")]
    mock_msg.content[0].text = json.dumps(data) if isinstance(data, (dict, list)) else data
    return mock_msg


@pytest.mark.parametrize("unassessed", [False, True])
def test_full_pipeline(tmp_path, mocker, unassessed):
    """End-to-end: questionnaire file in, three output files out."""
    questionnaire = tmp_path / "vendor_q.txt"
    questionnaire.write_text("Vendor: TestVendor B.V.\nISO 27001: Certified\nMFA: Yes")

    def mock_create(**kwargs):
        system = kwargs.get("system", "")
        messages = kwargs.get("messages", [])
        # Determine which call this is by inspecting the system prompt content
        if not system:
            # memo call — no system prompt
            return make_mock_response("Audit memo content.")
        if "orchestrator" in system.lower() or "vendor profile" in system.lower() or "applicable_frameworks" in system:
            return make_mock_response(PROFILE_RESPONSE)
        if "DORA" in system or "resilience" in system.lower() or "digital operational resilience" in system.lower():
            findings = (
                [{**entry, "status": "not assessed", "evidence": "Control documentation was unavailable."}
                 for entry in RESILIENCE_FINDINGS]
                if unassessed else RESILIENCE_FINDINGS
            )
            return make_mock_response(findings)
        # default: security agent
        return make_mock_response(SECURITY_FINDINGS)

    mock_client = MagicMock()
    mock_client.messages.create.side_effect = mock_create
    mocker.patch("anthropic.Anthropic", return_value=mock_client)
    mocker.patch("anthropic.Anthropic", return_value=mock_client)
    mocker.patch("anthropic.Anthropic", return_value=mock_client)
    mocker.patch("anthropic.Anthropic", return_value=mock_client)

    from main import run_pipeline
    outputs = run_pipeline(
        questionnaire_path=questionnaire,
        doc_paths=[],
        output_dir=tmp_path,
    )

    assert (tmp_path / "scorecard.xlsx").exists()
    assert (tmp_path / "gap_register.xlsx").exists()
    assert (tmp_path / "audit_memo.docx").exists()

    with outputs["scorecard_csv"].open(newline="", encoding="utf-8") as file:
        score = next(row for row in csv.DictReader(file) if row["Framework"] == "DORA")
    with outputs["gap_register_csv"].open(newline="", encoding="utf-8") as file:
        finding = next(row for row in csv.DictReader(file) if row["Control ID"] == "Art.9")
    expected = "Not Assessed" if unassessed else "Green"
    assert score["RAG Status"] == expected
    assert score["Not Assessed"] == str(int(unassessed))
    assert finding["Status"] == ("Not Assessed" if unassessed else "Compliant")

    workbook = load_workbook(outputs["scorecard_xlsx"], read_only=True)
    try:
        row = next(row for row in workbook.active.values if row[0] == "DORA")
        assert (row[1], row[-1]) == (expected, int(unassessed))
    finally:
        workbook.close()

    notice = "Explicitly not assessed controls: 1."
    memo = "\n".join(paragraph.text for paragraph in Document(outputs["memo_docx"]).paragraphs)
    assert (notice in memo) is unassessed
    assert (notice in outputs["memo_html"].read_text()) is unassessed
