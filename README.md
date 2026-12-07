# CookieGuard AI

Local authentication-cookie policy checks for browser agents, automated tests, MCP clients,
and Chrome. CookieGuard evaluates observed cookie security attributes and returns actionable
findings without including cookie values in audit reports.

[![PyPI](https://img.shields.io/pypi/v/cookieguard?style=flat-square)](https://pypi.org/project/cookieguard/)
[![PyPI downloads](https://img.shields.io/pepy/dt/cookieguard-browser-use?style=flat-square&color=3775A9&label=Browser%20Use%20downloads)](https://pepy.tech/projects/cookieguard-browser-use)
[![npm](https://img.shields.io/npm/v/cookieguard-ci?style=flat-square&label=CLI)](https://www.npmjs.com/package/cookieguard-ci)
[![npm downloads](https://img.shields.io/npm/dt/cookieguard-ci?style=flat-square&color=cb3837&label=npm%20downloads)](https://www.npmjs.com/package/cookieguard-ci)
[![CI](https://img.shields.io/github/actions/workflow/status/aiscihub/cookieguard-ai/cookieguard-ci.yml?branch=main&style=flat-square)](https://github.com/aiscihub/cookieguard-ai/actions/workflows/cookieguard-ci.yml)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)

[Website and demonstrations](https://aiscihub.github.io/cookieguard-ai/#demos) · [Documentation](#documentation)

## Quick start

Choose the integration for your workflow. Developer integrations require **Node.js 24+**;
Browser Use also requires **Python 3.11+** and Chrome or Chromium.

Use only applications you own or are authorized to test. Replace `http://127.0.0.1:3000`
and `session_id` with your application's exact origin and authentication-cookie name.
Version 0.5.0 removes package analytics. See [Privacy](PRIVACY.md).

### Browser Use (Python)

```bash
pip install cookieguard==0.5.0
```

Wrap the login in your existing async workflow. Use the same started browser `session`
as your `agent`, configured with `BrowserProfile(keep_alive=True)`.

```python
from cookieguard import CookieGuardAudit

async with CookieGuardAudit(
    allowed_origins=["http://127.0.0.1:3000"],
    auth_cookies=["session_id"],
) as audit:
    await audit.start(session)
    await agent.run()
    result = await audit.finish()
    result.assert_policy()
```

[Full Browser Use setup](integrations/python/README.md) · [Installation requirements](integrations/python/docs/install.md)

### Playwright

Install the adapter in your existing Playwright test project:

```bash
npm install --save-dev @aiscihub/cookieguard-playwright@0.5.0
```

Start collection before your login steps and enforce the result afterward:

```js
import { startCookieAudit, assertCookiePolicy } from "@aiscihub/cookieguard-playwright";

const audit = startCookieAudit(context, {
  origins: ["http://127.0.0.1:3000"],
  policy: { authCookies: ["session_id"] },
});
try {
  // Run your existing login test here.
  assertCookiePolicy(await audit.evaluate());
} finally {
  audit.dispose();
}
```

[Playwright guide](packages/playwright/README.md) · [Fail-closed CI gate example](examples/playwright-gate)

### CLI and GitHub Actions

Check an endpoint on your own running test application that returns `Set-Cookie` headers:

```bash
npx cookieguard-ci@0.5.0 scan http://127.0.0.1:3000 --auth-cookie session_id
```

The CLI does not perform a browser login. Use Playwright or Browser Use when authentication
requires a browser workflow. See the [CI guide](docs/CI_GUIDE.md) for GitHub Actions and reports.

### MCP server

1. Save the [example configuration](examples/mcp/cookieguard.example.json) outside agent-writable directories. Set `allowedOrigins` and `policy.authCookies`.
2. Configure your MCP client to launch the local stdio server with:

```bash
npx --yes @aiscihub/cookieguard-mcp@0.5.0 --config /absolute/path/cookieguard.json
```

[Client setup and available tools](packages/mcp/README.md).

### Agent Skill

Copy [`skills/cookieguard-browser-auth-security/`](skills/cookieguard-browser-auth-security)
into `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.
See the [skill installation guide](skills/cookieguard-browser-auth-security/README.md#install-the-skill).

## Browser extension

1. Download or clone this repository.
2. Open `chrome://extensions/` and enable Developer mode.
3. Select **Load unpacked** and choose `extension-standalone/`.

[Extension guide](https://aiscihub.github.io/cookieguard-ai/extension.html)

## Audit results

| Exit code | Result | Meaning |
| --- | --- | --- |
| 0 | PASS | Configured policy passed. |
| 1 | FAIL | Confirmed policy violation. |
| 2 | INCOMPLETE | Required evidence is missing or the audit could not finish. |

Checks cover `HttpOnly`, `Secure`, `SameSite`, domain scope, lifetime, cookie prefixes,
regressions, and optional session lifecycle and Web Storage checks. See the
[rule reference](docs/CI_GUIDE.md#supported-checks). Model-based classification provides
candidates; your configured policy and observed evidence determine the result.

## Documentation

- [Browser Use policy and options](integrations/python/docs/policy.md) · [CI guide](docs/CI_GUIDE.md) · [MCP guide](packages/mcp/README.md)
- [Capabilities](cookieguard.capabilities.json) · [Agent discovery](docs/agent-discovery.md)
- [Cookie database](https://aiscihub.github.io/cookieguard-ai/database.html) · [Research](https://aiscihub.github.io/cookieguard-ai/report.html)
- [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Privacy](PRIVACY.md)

PASS is not a security certification. CookieGuard for Browser Use is a community integration. Manual extension
exports may contain cookie values; review them before sharing. Current source contains no
package analytics. See [Privacy](PRIVACY.md) for released versions and third-party tools.

Licensed under [MIT](LICENSE).
