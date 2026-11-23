# Dependencies and evidence scope

`requirements.txt` is the existing authoritative set of exact runtime and test
versions, including transitive dependencies. `requirements-ci.txt` is the generated
CI hashlock for those same versions (uv 0.11.28); regenerate it with
`uv pip compile requirements.txt --generate-hashes --only-binary=:all:
--python-version 3.11 -o requirements-ci.txt`. The Python 3.12 environment resolves
those versions and passes `pip check`. CI verifies both Python 3.11 and 3.12 on
Ubuntu 24.04. Installing wheel files avoids source-build scripts; it does not
prove package integrity or safety. No packages are upgraded by this change.

`requirements-claude-code.txt` adds the optional Claude Agent SDK and its bundled
native Claude Code binary. It is not installed or invoked by these offline tests.
The suite replaces it with a rejecting fake and uses local fake responses where
that backend is exercised. Provider compatibility, live model identifiers,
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
