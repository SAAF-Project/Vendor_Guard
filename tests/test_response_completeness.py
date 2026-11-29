"""Complete synthetic provider responses only; no model/tenant evaluation."""
import json
from types import SimpleNamespace

import pytest
from anthropic.types import Message, TextBlock, ThinkingBlock

from agents.base import extract_json, extract_json_list
from agents.llm import ModelCallError, complete
from agents.security_agent import run_security_agent
from synthesizer.synthesizer import compute_rag_scorecard
from tests.conftest import (
    FakeAssistantMessage,
    FakeResultMessage,
    FakeStreamEvent,
    FakeSystemMessage,
    FakeTaskNotificationMessage,
    FakeTaskProgressMessage,
    FakeTaskStartedMessage,
    FakeTaskUpdatedMessage,
    FakeTextBlock,
    FakeThinkingBlock,
    FakeUserMessage,
)
from tests.test_backends import install_fake_query


PASSING_FINDING = json.dumps([{
    "framework": "ISO 27001",
    "control_id": "A.1",
    "control_name": "Example",
    "status": "Compliant",
    "severity": "Info",
    "evidence": "synthetic",
    "recommendation": "Review",
}])


def api_response(mocker, blocks, stop="end_turn"):
    client = mocker.MagicMock()
    client.messages.create.return_value = SimpleNamespace(content=blocks, stop_reason=stop)
    mocker.patch("anthropic.Anthropic", return_value=client)
    return client


def typed_api_response(mocker, **metadata):
    message = Message(
        id="synthetic", model="same-model", role="assistant", type="message",
        stop_reason="end_turn", content=[TextBlock(type="text", text=PASSING_FINDING)],
        usage={"input_tokens": 1, "output_tokens": 1},
        **metadata,
    )
    client = api_response(mocker, message.content)
    client.messages.create.return_value = message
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


@pytest.fixture
def assert_rejected_pipeline(tmp_path, mocker):
    import main
    from models.finding import VendorProfile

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

    def check(error, match=None):
        events = []
        with pytest.raises(error, match=match):
            main.run_pipeline(questionnaire, [], output, lambda *args, **kwargs: events.append(args))
        assert {path.name: path.read_bytes() for path in output.iterdir()} == prior
        assert ("security", "error") in events
        assert not any(stage in ("scorecard", "memo", "outputs") for stage, _ in events)

    return check


@pytest.mark.parametrize("stop,raw,error", [
    ("max_tokens", PASSING_FINDING[:-1] + ",{", ModelCallError),
    ("end_turn", '[{"framework":"ISO 27001"},', ValueError),
])
def test_failed_response_preserves_prior_reports_and_never_publishes_green(
    mocker, assert_rejected_pipeline, stop, raw, error,
):
    client = api_response(mocker, [text(raw)], stop)
    assert_rejected_pipeline(error)
    assert client.messages.create.call_count == 1


def test_api_refusal_metadata_blocks_green_at_the_pipeline(mocker, assert_rejected_pipeline):
    client = typed_api_response(mocker, stop_details={"type": "refusal"})
    assert_rejected_pipeline(ModelCallError, match="refusal")
    assert client.messages.create.call_count == 1


def test_api_completed_typed_message_still_reaches_scorecard(mocker):
    typed_api_response(mocker)
    findings = run_security_agent("synthetic vendor")
    assert compute_rag_scorecard(findings)["ISO 27001"]["rag"] == "Green"


@pytest.mark.parametrize("messages,terminal,reason", [
    pytest.param([], {"deferred_tool_use": SimpleNamespace(id="tool-1", name="Read", input={})},
                 "tool", id="deferred-tool"),
    pytest.param([], {"permission_denials": [{"tool_name": "Read", "tool_use_id": "tool-1"}]},
                 "tool", id="permission-denial"),
    pytest.param([FakeUserMessage([SimpleNamespace(tool_use_id="tool-1", content="synthetic result")])],
                 {}, "user", id="tool-result-user-message"),
    pytest.param([FakeStreamEvent({"type": "content_block_delta"})],
                 {}, "partial", id="partial-stream"),
    pytest.param([FakeAssistantMessage([FakeTextBlock("")], parent_tool_use_id="tool-1")],
                 {}, "tool", id="tool-associated-assistant-message"),
    pytest.param([FakeTaskProgressMessage("task_progress", {}, {"tool_uses": 1})],
                 {}, "tool activity", id="task-progress-tool-count"),
    pytest.param([FakeTaskProgressMessage("task_progress", {}, {"tool_uses": 0}, tool_use_id="tool-1")],
                 {}, "tool activity", id="task-progress-tool-id"),
    pytest.param([FakeTaskProgressMessage("task_progress", {}, {"tool_uses": 0}, last_tool_name="Read")],
                 {}, "tool activity", id="task-progress-tool-name"),
])
def test_sdk_tool_affected_or_partial_responses_preserve_prior_reports(
    monkeypatch, assert_rejected_pipeline, messages, terminal, reason,
):
    monkeypatch.setenv("VENDORGUARD_BACKEND", "claude-code")
    calls = install_fake_query(monkeypatch, [
        FakeSystemMessage("init", {}),
        *messages,
        FakeAssistantMessage([FakeTextBlock(PASSING_FINDING)]),
        FakeResultMessage(result=PASSING_FINDING, **terminal),
    ])
    assert_rejected_pipeline(ModelCallError, match=reason)
    assert len(calls) == 1


@pytest.mark.parametrize("kind", ["task-notification", "peer", "unknown-kind"])
def test_sdk_injected_result_preserves_prior_reports(monkeypatch, assert_rejected_pipeline, kind):
    monkeypatch.setenv("VENDORGUARD_BACKEND", "claude-code")
    calls = install_fake_query(monkeypatch, [
        FakeSystemMessage("init", {"tools": []}),
        FakeAssistantMessage([FakeTextBlock(PASSING_FINDING)]),
        FakeResultMessage(result=PASSING_FINDING, origin={"kind": kind}),
    ])
    assert_rejected_pipeline(ModelCallError, match="origin")
    assert len(calls) == 1


@pytest.mark.parametrize("event,reason", [
    pytest.param(FakeTaskStartedMessage("task_started", {}, tool_use_id="tool-start"),
                 "tool activity", id="start-tool-id"),
    pytest.param(FakeTaskStartedMessage("task_started", {}, task_type="local_agent"),
                 "delegated task", id="delegated-agent-start-without-tool-id"),
    pytest.param(FakeTaskStartedMessage("task_started", {}, task_type="local_workflow"),
                 "delegated task", id="delegated-workflow-start-without-tool-id"),
    pytest.param(FakeTaskNotificationMessage("task_notification", {}, tool_use_id="tool-end"),
                 "tool activity", id="completion-tool-id-without-usage"),
    pytest.param(FakeTaskNotificationMessage("task_notification", {}, usage={"tool_uses": 1}),
                 "tool activity", id="completion-tool-count-without-id"),
    pytest.param(FakeTaskUpdatedMessage("task_updated", {}, "task-1", {"status": "killed"}),
                 "background task", id="terminal-background-update"),
    pytest.param(FakeTaskUpdatedMessage("task_updated", {}, "task-1", {"end_time": 5}),
                 "background task", id="background-update-without-status"),
    pytest.param(FakeTaskUpdatedMessage("task_updated", {}, "", {"status": "running"}),
                 "background task", id="background-patch-without-task-id"),
])
def test_sdk_task_events_even_after_result_preserve_prior_reports(
    monkeypatch, assert_rejected_pipeline, event, reason,
):
    monkeypatch.setenv("VENDORGUARD_BACKEND", "claude-code")
    calls = install_fake_query(monkeypatch, [
        FakeAssistantMessage([FakeTextBlock(PASSING_FINDING)]),
        FakeResultMessage(result=PASSING_FINDING),
        event,
    ])
    assert_rejected_pipeline(ModelCallError, match=reason)
    assert len(calls) == 1


@pytest.mark.parametrize("origin", [None, {"kind": "human"}])
def test_sdk_status_metadata_and_empty_permission_denials_still_pass(monkeypatch, origin):
    monkeypatch.setenv("VENDORGUARD_BACKEND", "claude-code")
    install_fake_query(monkeypatch, [
        FakeSystemMessage("init", {"tools": []}),
        FakeTaskStartedMessage("task_started", {}),
        FakeTaskStartedMessage("task_started", {}, task_type="diagnostic"),
        FakeTaskProgressMessage("task_progress", {}, {"tool_uses": 0}),
        FakeTaskNotificationMessage("task_notification", {}),
        FakeTaskNotificationMessage("task_notification", {}, usage={"tool_uses": 0}),
        FakeAssistantMessage([FakeTextBlock(PASSING_FINDING)]),
        FakeResultMessage(result=None, permission_denials=[], origin=origin),
        FakeTaskUpdatedMessage("task_updated", {}, "", {}),
        FakeSystemMessage("diagnostic_metrics", {"usage": {"tool_uses": 4}}),
        FakeSystemMessage("status", {"status": None}),
    ])
    findings = run_security_agent("synthetic vendor")
    assert compute_rag_scorecard(findings)["ISO 27001"]["rag"] == "Green"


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
