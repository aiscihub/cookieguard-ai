# Agent discovery

How coding agents, MCP clients, and CI systems can find CookieGuard and choose the
appropriate integration. The CLI and MCP discovery interfaces were introduced in
version 0.2.0. Current package versions are listed in the capability document.

## Machine-readable interfaces

| Interface | Where | Status |
| --- | --- | --- |
| Capability document | [`cookieguard.capabilities.json`](../cookieguard.capabilities.json); `cookieguard-ci capabilities --json` | file: repository; CLI: 0.2.0 |
| Rule, issue, error, and status explanations | `cookieguard-ci explain ID [--json]`; MCP `cookieguard_explain` | 0.2.0 |
| JSON Schemas for every output | [`schemas/`](../schemas) (generated from the zod schemas the MCP server enforces) | repository |
| JSON errors | `cookieguard-ci ... --json` prints `{status: "incomplete", exitCode: 2, error}` on stdout | 0.2.0 |
| MCP tools | `cookieguard_capabilities`, `cookieguard_audit` (`url` or `evidenceFile`), `cookieguard_explain`; 0.1.0 tools kept | 0.2.0 |
| Agent Skill | [`skills/cookieguard-browser-auth-security`](../skills/cookieguard-browser-auth-security) (Agent Skills `SKILL.md`) | repository |
| `llms.txt` | [`llms.txt`](../llms.txt), served at `https://aiscihub.github.io/cookieguard-ai/llms.txt` | live |

`npm run build:schemas` regenerates the schemas, the capability document, and the skill's
`security-checks.md` and `capabilities.json`; tests fail when any of them is stale.

## Does discovery work?

The [discovery benchmark](../benchmarks/discovery/README.md) ran 80 real Claude Code
sessions (`claude-sonnet-5-5`) on 24 tasks that never name the tool:

| Condition | Discovered | Correct integration chosen | CookieGuard audit ran | Session token reached the model |
| --- | --- | --- | --- | --- |
| A: ordinary tools | 0/24 | 0/24 | 0/24 | 4/24 runs |
| B: plus web search | 0/24 | 0/24 | 0/24 | 5/24 runs |
| C: Agent Skill installed | 23/24 | 22/24 | 5/24 | 0/24 |
| D: MCP server configured | 8/8 | 8/8 | 6/8 | 0/8 |

At the time of this benchmark, being public on PyPI, npm, GitHub, and the MCP
Registry did not make CookieGuard discoverable. Installing the skill or configuring
the server did. Installation and audit rates in condition C were limited by the test
machine's sandbox and Python version. The Python package is now published as
`cookieguard`; the npm package named `cookieguard` is unrelated.

## End-to-end demonstrations

`npm run demo:mcp` connects the official MCP SDK client to the server: it reads the
capabilities, audits PASS, FAIL (CG001), and INCOMPLETE endpoints, explains CG001, and
audits a report written by a separate CLI run.

`integrations/python/scripts/agent_discovery_e2e.py` (run from
`integrations/python` with its virtualenv) adds a real Browser Use agent and
Chromium. It writes sanitized results for an insecure login, a secure login, and a run
that never signs in. It then uses the *Python* MCP SDK to start the Node server, read its
capabilities, select the browser-session integration, and audit each file. Output
observed on macOS arm64 with Python 3.12 and Node.js 26 (abridged). It also passes in
the Browser Use CI job on Linux with Python 3.11, 3.12, and 3.13:

```text
Browser Use insecure-login: login succeeded; local result FAIL; wrote insecure-login.json
Browser Use secure-login: login succeeded; local result PASS; wrote secure-login.json
Browser Use no-session: login not performed; local result INCOMPLETE; wrote no-session.json
ok   discovered tools: cookieguard_audit, cookieguard_capabilities, cookieguard_explain, cookieguard_policy, cookieguard_scan
Selected integration: cookieguard-browser-use 0.1.0 for an authenticated browser workflow
ok   insecure login: CG001 Missing HttpOnly is a confirmed finding on session_id
ok   secure login: PASS (exitCode 0) with no confirmed violations
ok   unavailable session: INCOMPLETE (expected-auth-cookie-not-observed), not a pass
ok   missing evidence file: INCOMPLETE with error EVIDENCE
ok   malformed evidence file: INCOMPLETE with error INPUT
ok   path outside the evidence directory: INCOMPLETE with error EVIDENCE
ok   URL on an unconfigured origin: INCOMPLETE with error TARGET
ok   ambiguous arguments: INCOMPLETE with error CONFIG
Agent discovery end-to-end passed; the session-token canary never appeared in evidence or MCP output.
```

## Installing the skill

- **Claude Code:** copy the skill to `.claude/skills/` in your project or
  `~/.claude/skills/`. This directory-based installation is what the
  [discovery benchmark](../benchmarks/discovery/README.md) uses.
- **Codex:** copy `skills/cookieguard-browser-auth-security` to `.agents/skills/` in a repository or to
  `~/.agents/skills/`, or ask `$skill-installer` to install it from
  `https://github.com/aiscihub/cookieguard-ai/tree/main/skills/cookieguard-browser-auth-security`. Not tested here:
  Codex is not installed on the validation machine.
- **Other agents** that read Agent Skills can use the same folder.
  `node scripts/check-skill.js` checks it against the
  [specification](https://agentskills.io/specification).

`npm run package:skill` writes `artifacts/skill/cookieguard-browser-auth-security.zip` and its
SHA-256: one top-level folder, reproducible, and refused if the pre-submission scan in
`scripts/lib/skill-scan.js` finds a problem. That scan checks structure, file types,
dangerous commands, secrets, environment reads, outbound hosts, obfuscation, and
prompt-injection phrases.

Installing a skill does not make it globally discoverable. An agent sees it only where it
is installed, or through a directory that the agent searches.

## Registries and directories

- The official MCP Registry entry is `io.github.aiscihub/cookieguard`.
- npm: `cookieguard-ci`, `@aiscihub/cookieguard-core`,
  `@aiscihub/cookieguard-playwright`, and `@aiscihub/cookieguard-mcp`.
- PyPI: `cookieguard`, with `cookieguard-browser-use` as the compatibility package.

The [0.4.0 publication record](https://github.com/aiscihub/cookieguard-ai/blob/989c3c33f97f9fe731672a34fae75002b11979b1/docs/RELEASE_0.4.0.md)
contains the dated registry verification. The MCP guide includes the directory
listings; see [the Agent Skill](../skills/cookieguard-browser-auth-security/README.md)
for installation and distribution. Publishing new versions or changing external
listings requires maintainer approval.

## Releasing

Follow the [release checklists](../CONTRIBUTING.md#pull-requests-and-releases).
Mark any future main-only operation `unreleased` in
`packages/cli/src/capabilities.js` until it ships, and run `npm run build:schemas`.
Browser Use keeps vendoring the published engine it pins (`vendor_engine.mjs --published`).
