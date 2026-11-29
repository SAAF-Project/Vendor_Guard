"""
Model access for every agent, behind one function: complete().

Two backends, chosen with the VENDORGUARD_BACKEND environment variable
(or `main.py --backend`):

- "api" (default): the Anthropic API via the `anthropic` SDK, authenticated
  with ANTHROPIC_API_KEY.
- "claude-code": the Claude Agent SDK, which runs Claude Code under the user's
  own account: their Claude login, or their API key if one is set. Vendor Guard
  never handles credentials; Claude Code does. Install with
  `pip install --only-binary :all: -r requirements-claude-code.txt`.

The claude-code backend is locked down for untrusted vendor documents: no
built-in tools, no MCP servers, none of the user's Claude Code settings, hooks
or CLAUDE.md files, and a single turn.
"""
import asyncio
import os

import anthropic

BACKENDS = ("api", "claude-code")
DEFAULT_BACKEND = "api"
ENV_VAR = "VENDORGUARD_BACKEND"

# Used when a caller has no system prompt: an empty one would make Claude Code
# fall back to its own coding-assistant prompt.
NEUTRAL_SYSTEM_PROMPT = "Follow the user's instructions exactly."


class ModelCallError(RuntimeError):
    """A model call failed or returned no usable answer."""


def get_backend() -> str:
    backend = os.environ.get(ENV_VAR, DEFAULT_BACKEND).strip().lower()
    if backend not in BACKENDS:
        raise ValueError(f"{ENV_VAR}={backend!r} is not one of {', '.join(BACKENDS)}")
    return backend


def complete(*, model: str, system: str | None, user: str, max_tokens: int) -> str:
    """Send one system + user prompt to Claude and return the response text."""
    if get_backend() == "claude-code":
        return _complete_claude_code(model=model, system=system, user=user)
    return _complete_api(model=model, system=system, user=user, max_tokens=max_tokens)


def _complete_api(*, model: str, system: str | None, user: str, max_tokens: int) -> str:
    client = anthropic.Anthropic()
    kwargs = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": user}],
    }
    if system:
        kwargs["system"] = system
    message = client.messages.create(**kwargs)
    if message.stop_reason != "end_turn":
        raise ModelCallError("Anthropic returned an incomplete response.")
    stop_details = getattr(message, "stop_details", None)
    if getattr(stop_details, "type", None) == "refusal":
        raise ModelCallError("Anthropic returned refusal metadata.")
    if not isinstance(message.content, list) or not message.content:
        raise ModelCallError("Anthropic returned an empty response.")
    texts = []
    for block in message.content:
        kind = getattr(block, "type", None)
        if kind == "text" and isinstance(getattr(block, "text", None), str):
            texts.append(block.text)
        elif kind == "thinking" and all(
            isinstance(getattr(block, field, None), str) for field in ("thinking", "signature")
        ):
            pass  # Opaque provider metadata, never evidence or instructions.
        elif kind == "redacted_thinking" and isinstance(getattr(block, "data", None), str):
            pass
        else:
            raise ModelCallError("Anthropic returned unsupported or malformed content.")
    text = "".join(texts)
    if not text.strip():
        raise ModelCallError("Anthropic returned an empty response.")
    return text


def _complete_claude_code(*, model: str, system: str | None, user: str) -> str:
    try:
        from claude_agent_sdk import (
            AssistantMessage,
            ClaudeAgentOptions,
            ResultMessage,
            StreamEvent,
            TaskNotificationMessage,
            TaskProgressMessage,
            TaskStartedMessage,
            TaskUpdatedMessage,
            TextBlock,
            ThinkingBlock,
            UserMessage,
            query,
        )
    except ImportError as exc:
        raise ModelCallError(
            "The claude-code backend needs the Claude Agent SDK. Install it with: "
            "pip install --only-binary :all: -r requirements-claude-code.txt"
        ) from exc

    options = ClaudeAgentOptions(
        system_prompt=system or NEUTRAL_SYSTEM_PROMPT,
        model=model,
        tools=[],                 # no Bash/Read/Edit/WebFetch: documents can't trigger actions
        setting_sources=[],       # ignore the user's settings, hooks and CLAUDE.md
        strict_mcp_config=True,   # no MCP servers beyond the (empty) set passed here
        max_turns=1,
        include_partial_messages=False,
    )

    async def run() -> str:
        texts: list[str] = []
        result = None
        async for message in query(prompt=user, options=options):
            if isinstance(message, UserMessage):
                # This single-prompt query requests no replay or tool results.
                raise ModelCallError("Claude Code returned an unexpected user message.")
            elif isinstance(message, StreamEvent):
                raise ModelCallError("Claude Code returned an unexpected partial stream event.")
            elif isinstance(message, (TaskStartedMessage, TaskProgressMessage, TaskNotificationMessage)):
                usage = None if isinstance(message, TaskStartedMessage) else message.usage
                if (message.tool_use_id
                        or (isinstance(message, TaskProgressMessage) and message.last_tool_name)
                        or (usage is not None and usage.get("tool_uses", 0) > 0)):
                    raise ModelCallError("Claude Code reported tool activity in a task lifecycle event.")
                if isinstance(message, TaskStartedMessage) and message.task_type in ("local_agent", "local_workflow"):
                    raise ModelCallError("Claude Code reported delegated task activity.")
            elif isinstance(message, TaskUpdatedMessage) and (message.task_id or message.patch):
                # The SDK uses this event for background task state changes,
                # including terminal updates with no task notification.
                raise ModelCallError("Claude Code reported a background task update.")
            elif isinstance(message, AssistantMessage):
                if result is not None:
                    raise ModelCallError("Claude Code returned content after its result.")
                if message.error:
                    raise ModelCallError(_explain_error(message.error))
                if message.parent_tool_use_id is not None:
                    raise ModelCallError("Claude Code returned tool-associated content.")
                # These metadata fields are optional in the locked Agent SDK.
                # An explicit incomplete stop must never be hidden by a success result.
                if message.stop_reason not in (None, "end_turn"):
                    raise ModelCallError("Claude Code returned an incomplete response.")
                if not isinstance(message.content, list):
                    raise ModelCallError("Claude Code returned malformed content.")
                for block in message.content:
                    if isinstance(block, TextBlock) and isinstance(block.text, str):
                        texts.append(block.text)
                    elif isinstance(block, ThinkingBlock) and all(
                        isinstance(getattr(block, field, None), str)
                        for field in ("thinking", "signature")
                    ):
                        pass  # Opaque metadata, not assessment text.
                    else:
                        raise ModelCallError("Claude Code returned unsupported or malformed content.")
            elif isinstance(message, ResultMessage):
                if result is not None:
                    raise ModelCallError("Claude Code returned multiple results.")
                result = message
        if result is None:
            raise ModelCallError("Claude Code ended without a result.")
        if result.is_error:
            detail = "; ".join(result.errors or []) or result.subtype
            status = f" (HTTP {result.api_error_status})" if result.api_error_status else ""
            raise ModelCallError(f"Claude Code reported an error{status}: {detail}")
        if result.deferred_tool_use is not None or result.permission_denials:
            raise ModelCallError("Claude Code reported a deferred or denied tool call.")
        if result.origin is not None and result.origin.get("kind") != "human":
            raise ModelCallError("Claude Code returned a result with an unexpected prompt origin.")
        if (result.is_error is not False or result.subtype != "success"
                or result.stop_reason not in (None, "end_turn")
                or result.terminal_reason not in (None, "completed")
                or result.errors or result.api_error_status is not None):
            raise ModelCallError("Claude Code did not report successful completion.")
        joined = "".join(texts)
        text = result.result if result.result is not None else joined
        if not isinstance(text, str):
            raise ModelCallError("Claude Code returned malformed result text.")
        if texts and result.result is not None and joined != result.result:
            raise ModelCallError("Claude Code returned contradictory response text.")
        if not text.strip():
            raise ModelCallError("Claude Code returned an empty response.")
        return text

    return asyncio.run(run())


def _explain_error(error: str) -> str:
    if error == "authentication_failed":
        return ("Claude Code is not logged in. Run `claude` once and sign in with your own "
                "account (or set ANTHROPIC_API_KEY), then retry.")
    if error == "billing_error":
        return "Claude Code reported a billing problem on your account."
    if error == "rate_limit":
        return "Claude Code hit your account's rate limit. Wait and retry."
    return f"Claude Code returned an error: {error}"
