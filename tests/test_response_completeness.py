"""Complete synthetic provider responses only; no model/tenant evaluation."""
import json
from types import SimpleNamespace

import pytest
from anthropic.types import Message, TextBlock, ThinkingBlock

from agents.base import extract_json, extract_json_list
from agents.llm import ModelCallError, complete
from tests.conftest import FakeAssistantMessage, FakeResultMessage, FakeTextBlock, FakeThinkingBlock
from tests.test_backends import install_fake_query


def api_response(mocker, blocks, stop="end_turn"):
    client = mocker.MagicMock()
    client.messages.create.return_value = SimpleNamespace(content=blocks, stop_reason=stop)
    mocker.patch("anthropic.Anthropic", return_value=client)
    return client


def text(value):
    return SimpleNamespace(type="text", text=value)


@pytest.mark.parametrize("stop", ["max_tokens", "tool_use", "stop_sequence", "pause_turn", "refusal", None])
def test_api_incomplete_stop_cannot_become_findings(mocker, stop):
    from agents.security_agent import run_security_agent
    api_response(mocker, [text('[]')], stop)
    with pytest.raises(ModelCallError, match="incomplete"):
        run_security_agent("synthetic vendor")


@pytest.mark.parametrize("blocks", [
    [], [text(7)], [text(" ")],
    [text("[]"), SimpleNamespace(type="tool_use", name="irrelevant")],
    [text("[]"), SimpleNamespace(type="unknown")],
    [text("[]"), SimpleNamespace(type="thinking", thinking="opaque", signature=None)],
    [text("[]"), SimpleNamespace(type="redacted_thinking", data=7)],
])
def test_api_malformed_or_nontext_content_rejected(mocker, blocks):
    api_response(mocker, blocks)
    with pytest.raises(ModelCallError):
        complete(model="m", system="s", user="u", max_tokens=10)


def test_api_joins_all_text_and_preserves_sdk_thinking_compatibility(mocker):
    # Actual installed SDK types, not permissive MagicMock attributes.
    message = Message(id="synthetic", model="same-model", role="assistant", type="message",
        stop_reason="end_turn", stop_sequence=None,
        content=[ThinkingBlock(type="thinking", thinking="opaque", signature="sig"),
                 TextBlock(type="text", text='[{"a":'), TextBlock(type="text", text='1}]')],
        usage={"input_tokens": 1, "output_tokens": 1})
    client = api_response(mocker, message.content)
    client.messages.create.return_value = message
    result = complete(model="same-model", system="s", user="u", max_tokens=10)
    assert extract_json_list(result) == [{"a": 1}]
    assert client.messages.create.call_args.kwargs["model"] == "same-model"
    assert client.messages.create.call_count == 1


def test_api_redacted_thinking_is_metadata_only(mocker):
    api_response(mocker, [SimpleNamespace(type="redacted_thinking", data="opaque"), text("[]")])
    assert complete(model="m", system="s", user="u", max_tokens=10) == "[]"


def test_api_second_text_is_not_silently_discarded(mocker):
    from agents.security_agent import run_security_agent
    api_response(mocker, [text("[]"), text("Additional contradictory assessment")])
    with pytest.raises(ValueError):
        run_security_agent("synthetic vendor")


@pytest.mark.parametrize("raw", [
    '[{"a":1},{"b":', '[{"a":1}] trailing', 'preamble [{"a":1}]',
    '[{"a":1}] [{"b":2}]', '```json\n[]\n``` trailing',
    '{"a":1,"a":2}', '{"nested":{"a":1,"a":2}}',
    '[{"n":NaN}]', '[{"n":Infinity}]', '[{"n":-Infinity}]', '[{"n":1e999}]',
])
def test_json_rejects_incomplete_or_ambiguous_entire_answer(raw):
    with pytest.raises(ValueError):
        extract_json(raw)


@pytest.mark.parametrize("raw", ['[{"a":"literal } ["}]', '```json\n[{"a":"literal } ["}]\n```',
    '{"findings":[{"a":"literal } ["}]}', '{"a":"literal } ["}'])
def test_complete_array_object_wrapper_and_fence_remain_supported(raw):
    assert extract_json_list(raw) == [{"a": "literal } ["}]


@pytest.mark.parametrize("changes", [
    {"subtype": "error_max_turns"}, {"stop_reason": "max_tokens"},
    {"terminal_reason": "max_turns"}, {"terminal_reason": "aborted_streaming"},
    {"terminal_reason": "aborted_tools"}, {"errors": ["failure"]},
    {"is_error": None}, {"api_error_status": 429}, {"result": 7},
])
def test_sdk_terminal_result_must_confirm_completion(monkeypatch, changes):
    monkeypatch.setenv("VENDORGUARD_BACKEND", "claude-code")
    values = {"result": "[]", **changes}
    install_fake_query(monkeypatch, [FakeResultMessage(**values)])
    with pytest.raises(ModelCallError):
        complete(model="m", system="s", user="u", max_tokens=10)


@pytest.mark.parametrize("messages", [
    [FakeAssistantMessage([FakeTextBlock("[]")], stop_reason="max_tokens"), FakeResultMessage(result="[]")],
    [FakeAssistantMessage([FakeTextBlock("[]"), object()]), FakeResultMessage(result="[]")],
    [FakeAssistantMessage([FakeTextBlock("[]"), FakeThinkingBlock("opaque", None)]), FakeResultMessage(result="[]")],
    [FakeAssistantMessage([FakeTextBlock("[]"), FakeTextBlock(" extra")]), FakeResultMessage(result="[]")],
    [FakeResultMessage(result="[]"), FakeResultMessage(result="[]")],
    [FakeResultMessage(result="[]"), FakeAssistantMessage([FakeTextBlock("[]")])],
])
def test_sdk_mixed_contradictory_or_post_result_content_rejected(monkeypatch, messages):
    monkeypatch.setenv("VENDORGUARD_BACKEND", "claude-code")
    install_fake_query(monkeypatch, messages)
    with pytest.raises(ModelCallError):
        complete(model="m", system="s", user="u", max_tokens=10)


def test_sdk_supported_thinking_and_optional_native_metadata(monkeypatch):
    monkeypatch.setenv("VENDORGUARD_BACKEND", "claude-code")
    install_fake_query(monkeypatch, [
        FakeAssistantMessage([FakeThinkingBlock("opaque", "sig"), FakeTextBlock("["), FakeTextBlock("]")]),
        FakeResultMessage(result="[]", stop_reason=None, terminal_reason=None),
    ])
    assert complete(model="m", system="s", user="u", max_tokens=10) == "[]"


@pytest.mark.parametrize("stop,raw", [
    ("max_tokens", '[{"framework":"ISO 27001","control_id":"A.1","control_name":"Example",'
        '"status":"Compliant","severity":"Info","evidence":"synthetic","recommendation":"Review"},{'),
    ("end_turn", '[{"framework":"ISO 27001"},'),
])
def test_failed_response_preserves_prior_reports_and_never_publishes_green(tmp_path, mocker, stop, raw):
    import main
    from models.finding import VendorProfile
    from agents.security_agent import run_security_agent
    questionnaire = tmp_path / "questionnaire.txt"
    questionnaire.write_text("synthetic vendor")
    output = tmp_path / "reports"
    output.mkdir()
    prior = {name: ("previous " + name).encode() for name in main.OUTPUT_FILES}
    for name, data in prior.items():
        (output / name).write_bytes(data)
    profile = VendorProfile(name="Synthetic", sector="test", services=[], processes_personal_data=False,
        is_ai_system=False, is_dutch_government_vendor=False, applicable_frameworks=[])
    mocker.patch("main.build_vendor_profile", return_value=profile)
    mocker.patch("main.determine_frameworks", return_value=["security"])
    mocker.patch.dict(main.AGENT_MAP, {"security": run_security_agent})
    mocker.patch("main.run_document_validity_agent", return_value=[])
    client = api_response(mocker, [text(raw)], stop)
    events = []
    with pytest.raises((ModelCallError, ValueError)):
        main.run_pipeline(questionnaire, [], output, lambda *args, **kwargs: events.append(args))
    assert {name: (output / name).read_bytes() for name in prior} == prior
    assert ("security", "error") in events
    assert not any(stage in ("scorecard", "memo", "outputs") for stage, _ in events)
    assert client.messages.create.call_count == 1


def test_real_pdf_parser_with_updated_dependency(tmp_path):
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
    from utils.document_parser import parse_document
    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=200)
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica")})
    page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 12 Tf 20 100 Td (Synthetic vendor PDF) Tj ET")
    page[NameObject("/Contents")] = stream
    path = tmp_path / "synthetic.pdf"
    writer.write(path)
    assert parse_document(path) == "Synthetic vendor PDF"
