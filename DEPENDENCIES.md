# Dependencies and evidence scope

`requirements.txt` is the existing authoritative set of exact runtime and test
versions, including transitive dependencies. `requirements-ci.txt` is the generated
CI hashlock for those same versions (uv 0.11.28); regenerate it with
`uv pip compile requirements.txt --generate-hashes --only-binary=:all:
--python-version 3.11 -o requirements-ci.txt`. The Python 3.12 environment resolves
those versions and passes `pip check`. CI verifies both Python 3.11 and 3.12 on
Ubuntu 24.04. Installing wheel files avoids source-build scripts; it does not
prove package integrity or safety. The 2026-11-29 follow-up changes only
`pypdf` from 6.19.0 to 6.21.4: the complete 26-package exact set initially had
18 known advisories, all in pypdf; the patched set has no known advisories in
that dated scan, with no skipped packages. This is an explicit security update,
not an automatic release-age decision. The generated PDF extraction test and
all 291 offline/local tests pass after a fresh hash-verified installation.
All other versions, including the Anthropic SDK, remain unchanged. Advisory
results are time-bound and do not establish the absence of unknown defects.

`requirements-claude-code.txt` adds the optional Claude Agent SDK and its bundled
native Claude Code binary. It is not installed or invoked by these offline tests.
The suite replaces it with a rejecting fake and uses local fake responses where
that backend is exercised. The existing 0.2.153 protocol definitions were inspected
in the [official pinned source](https://github.com/anthropics/claude-agent-sdk-python/blob/v0.2.153/src/claude_agent_sdk/types.py).
`ThinkingBlock` is supported as opaque metadata. A successful `ResultMessage`
provides native completion; its optional `stop_reason` / `terminal_reason` may be
absent, but explicit incomplete/error states are rejected. API fixtures also use
real message types from the unchanged installed Anthropic SDK. This is protocol
inspection and offline evidence, not a live process or credential test. Provider compatibility, live model identifiers,
account terms and costs are not established by these tests.

The separate manifest job uses the existing Living Map validator at
`068ad51d476ae7090cd4abb8bf395be82e4b2f90` and hash-locked PyYAML from
`requirements-manifest.txt`. This is a development-only dependency. GitHub Actions
are pinned to reviewed commits; hosted images and Python patch releases can still
change, so this is not a fully hermetic execution environment.

Tests remove API credentials, reject unmocked Anthropic clients, replace the
Agent SDK and block outbound IPv4/IPv6 connections. Real loopback connections are
allowed for the web-UI access-control tests. Dependency installation can contact
the package index; the test phase makes no provider requests. This establishes
fixture/mock/local-server behaviour, not provider or Copilot-tenant behaviour.

For dependency updates: review release provenance and relevant security notices,
resolve the complete set, run `pip check`, and rerun the same suite before merging.
A fixed release-age delay alone is not evidence that a package is safe.
