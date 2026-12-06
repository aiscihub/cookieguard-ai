# CookieGuard AI

**A successful agent login is not a secure session cookie.**

CookieGuard checks authentication cookies against a developer-defined policy. It
runs the decision engine locally and returns **PASS**, **FAIL**, or **INCOMPLETE**,
with clear findings and fixes. Use it with AI browser agents, automated tests,
MCP clients, or the Chrome extension.

[![PyPI](https://img.shields.io/pypi/v/cookieguard?style=flat-square&label=PyPI)](https://pypi.org/project/cookieguard/)
[![npm](https://img.shields.io/npm/v/cookieguard-ci?style=flat-square&label=CLI)](https://www.npmjs.com/package/cookieguard-ci)
[![MCP](https://img.shields.io/npm/v/@aiscihub/cookieguard-mcp?style=flat-square&label=MCP)](https://www.npmjs.com/package/@aiscihub/cookieguard-mcp)
[![CI](https://img.shields.io/github/actions/workflow/status/aiscihub/cookieguard-ai/cookieguard-ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/aiscihub/cookieguard-ai/actions/workflows/cookieguard-ci.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)

**[Website & recorded demos](https://aiscihub.github.io/cookieguard-ai/#demos) · [Browser Use](integrations/python/README.md) · [CI guide](docs/CI_GUIDE.md) · [MCP](packages/mcp/README.md)**

## Quick start

**Browser agents** — install the Python package (Python 3.11+, Node.js 24+, and Chrome or Chromium):

```bash
pip install cookieguard==0.4.0
```

Follow the [Browser Use integration guide](integrations/python/README.md) to add the
audit to an existing agent. Your test code enforces the result, not the language model.

**CLI** — check headers from your own running local application (Node.js 24+):

```bash
npx cookieguard-ci@0.4.0 scan http://127.0.0.1:3000 --auth-cookie session_id
```

[Watch the demos](https://aiscihub.github.io/cookieguard-ai/#demos) to see a successful
login fail an insecure cookie policy, then pass with the corrected configuration.

## Integrations

| Tool | Use it for | Guide |
| --- | --- | --- |
| Browser Use | Check cookies from a real agent login | [Python integration](integrations/python/README.md) |
| Playwright | Enforce policy in existing browser tests | [Playwright guide](packages/playwright/README.md) · [CI gate](examples/playwright-gate) |
| CLI & GitHub Action | Check HTTP response headers in CI | [CLI & Action guide](docs/CI_GUIDE.md) |
| MCP server | Local, policy-scoped checks for coding agents | [MCP setup](packages/mcp/README.md) |
| Agent Skill | Help coding agents choose the appropriate checks | [Install the skill](skills/cookieguard-browser-auth-security/README.md#install-the-skill) |
| Chrome extension | Inspect cookies interactively | [Extension](#browser-extension) |

## What it checks

- `HttpOnly`, `Secure`, `SameSite`, domain scope, lifetime, and cookie prefixes.
- Policy regressions and ambiguous or missing evidence.
- Optional session lifecycle and Web Storage checks.

The local engine evaluates observed evidence and the configured policy. Model-based
classification provides candidates, not proof of authentication or exploitability.
Exit codes are **0** (pass), **1** (confirmed policy failure), and **2** (incomplete/error).
See the [full rule reference](docs/CI_GUIDE.md#supported-checks).

## Browser extension

Download or clone this repository, enable developer mode in `chrome://extensions/`,
and load `extension-standalone/` as an unpacked extension.
See the [extension page](https://aiscihub.github.io/cookieguard-ai/extension.html).

## Documentation

- [Architecture](docs/CI_ARCHITECTURE.md) · [Workflow and policy diagrams](https://aiscihub.github.io/cookieguard-ai/#workflow)
- [Cookie database](https://aiscihub.github.io/cookieguard-ai/database.html) · [Data guide](data/README.md) · [Research](https://aiscihub.github.io/cookieguard-ai/report.html)
- [Machine-readable capabilities](cookieguard.capabilities.json) · [Agent discovery](docs/agent-discovery.md)
- [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Privacy](PRIVACY.md)

## Privacy and scope

Audit only applications you own or are authorized to test. Audit reports do not
contain cookie values; manually exported extension data may contain them. PASS
means the configured checks passed, not a security certification.
CookieGuard for Browser Use is a community integration, not an official Browser Use package.

Current source includes no package analytics. Previously published 0.4.0 packages
are unchanged; set `DO_NOT_TRACK=1` when using them. See [Privacy](PRIVACY.md).

## Project

The original extension won the [Girls Who Code Challenge 2026](https://girlswhocode.com/news/gwc-challenge-2026-winners).
Released under the [MIT license](LICENSE).
