# CookieGuard CI

[Overview](../README.md) · [Browser Use](../integrations/python/README.md) · [Browser extension](../README.md#browser-extension) · **CI guide**

**Find insecure authentication cookies automatically — in your browser, your Playwright tests, and your CI pipeline.**

Catch insecure authentication-cookie configurations before they reach production.
CookieGuard CI checks server declarations and browser observations, explains the
evidence, and fails CI only for confirmed policy violations. Everything runs
locally. No account, API key, or cloud classifier is required. Version 0.4.0 adds
default-on [usage reporting](USAGE_METRICS.md); set `COOKIEGUARD_USAGE_METRICS=0`
or `DO_NOT_TRACK=1` to disable it.

**Authenticated workflows need [Playwright](#quick-start-playwright).** The CLI
and GitHub Action inspect HTTP response headers; they do **not** log in, execute
JavaScript, or reuse a browser session. When the cookie is created during login,
start the Playwright collector before your sign-in steps and session assertions.

## Watch the Playwright Demo

**A successful login can still fail CI.** In both real Chromium recordings, the
server accepts the session cookie and the browser reaches the authenticated
page. CookieGuard then checks that cookie's security attributes. Missing
`HttpOnly` causes **CG001 — Missing HttpOnly**, a real `CookiePolicyError`, and
Playwright's **1 failed** result. Adding `HttpOnly` makes the same policy
assertion succeed: **1 passed**.

**[Watch the 25-second Playwright demo (MP4)](https://aiscihub.github.io/cookieguard-ai/examples/browser-demo/cookieguard-ci-demo-25s.mp4).**
The combined recording shows the insecure and secure browser workflows beside
their actual captured Playwright output. The
[recording guide](../examples/browser-demo/README.md) explains how to recreate it;
the [video file](../examples/browser-demo/cookieguard-ci-demo-25s.mp4) is also included
in this repository.

Try the opt-in headless examples after the
[fresh-checkout setup](../examples/ci-demo/README.md#setup):

| Command | Expected Playwright result | Process exit |
| --- | --- | --- |
| `npm run demo:ci:fail` | Login succeeds; CookieGuard reports `CG001`; **1 failed** | **1**, intentional policy failure |
| `npm run demo:ci:pass` | Login succeeds; cookie policy passes; **1 passed** | **0**, success |

Run the commands separately; `&&` would stop after the intentional failure. Each
starts and stops its own test server. For a visible browser, use
`npm run demo:browser:fail` and `npm run demo:browser:pass`.
These demos are excluded from `npm run test:playwright`, which runs the original
eight integration tests. They demonstrate cookie-policy validation, not model
research accuracy or proof of an exploitable vulnerability.

## Project and public beta

CookieGuard CI extends the original CookieGuard AI project and its MIT-licensed
work. 🏆 **Winner — Girls Who Code Challenge 2026**:
[award announcement](https://girlswhocode.com/news/gwc-challenge-2026-winners),
[original demo](https://www.youtube.com/watch?v=_PhzLN31C04).
The Chrome extension, research artifacts, and original project history remain.

**[CookieGuard CI v0.1.0 — public beta](https://github.com/aiscihub/cookieguard-ai/releases/tag/ci-v0.1.0)
is available.** The npm CLI, Playwright adapter, and GitHub Action ship together
from this repository, using the same security engine. Published npm packages:
[`cookieguard-ci`](https://www.npmjs.com/package/cookieguard-ci),
[`@aiscihub/cookieguard-core`](https://www.npmjs.com/package/@aiscihub/cookieguard-core),
and [`@aiscihub/cookieguard-playwright`](https://www.npmjs.com/package/@aiscihub/cookieguard-playwright).
The latest published version is `0.4.0` under the default `latest` dist-tag
(0.1.0 was the public beta), maintained by
[`aiscihub`](https://www.npmjs.com/~aiscihub), together with the MCP package. See
the [0.4.0 publication record](https://github.com/aiscihub/cookieguard-ai/blob/989c3c33f97f9fe731672a34fae75002b11979b1/docs/RELEASE_0.4.0.md). The pinned historical Action
example is unchanged.

Verified on GitHub-hosted Linux with Chromium in the
[toolkit workflow](https://github.com/aiscihub/cookieguard-ai/actions/runs/39098406137)
and a [separate consumer repository](https://github.com/aiscihub/cookieguard-ci-consumer).
Its [passing workflow](https://github.com/aiscihub/cookieguard-ci-consumer/actions/runs/39099078667)
installs the public npm releases and uses the released remote Action.

## One cookie, one actionable failure

A developer identifies `session_id` as the application's authentication cookie.
The server omits HttpOnly. CookieGuard reports:

```text
HIGH CG001 — "session_id": Missing HttpOnly
  Fix: Set HttpOnly on the authentication cookie at the server.
Result: FAILED — 1 confirmed violations at or above high
```

This confirms a configuration violation. It does not demonstrate an XSS attack.
Classifier suggestions without developer evidence stay review items.

## Quick start: CLI

Requirements: **Node 24 or newer** and npm. Against your running local test
application, using its authentication-cookie name:

```bash
npx cookieguard-ci@0.4.0 scan http://localhost:3000 --auth-cookie session_id
```

The version pin keeps CI reproducible. The CLI itself needs no browser,
Python, or native model runtime. If the endpoint sets the cookie only after login,
use the Playwright integration below.

To try the included demo, clone this repository with Git. A full contributor
installation also installs test tooling and the optional ONNX adapter's
development dependency. Node 24 LTS is the tested runtime.

```bash
git clone https://github.com/aiscihub/cookieguard-ai.git
cd cookieguard-ai
npm ci
npm run demo
```

In another terminal in this checkout:

```bash
# Pass: exit 0
npx --no-install cookieguard-ci scan http://127.0.0.1:3000/secure --auth-cookie session_id

# Deliberately fail: exit 1
npx --no-install cookieguard-ci scan http://127.0.0.1:3000/missing-httponly --auth-cookie session_id

# JSON to stdout and an owner-readable file; deliberately exits 1
npx --no-install cookieguard-ci scan http://127.0.0.1:3000/missing-secure --auth-cookie session_id --format json --output report.json

npx --no-install cookieguard-ci --help
```

Stop the demo with Ctrl+C. For a CLI-only checkout installation:

```bash
npm ci --omit=dev --omit=optional --ignore-scripts
npm run build
```

This path is verified from a clean source checkout without development or
optional dependencies. The build uses Node's built-in modules to copy the engine
and licenses and verify exports; it needs no compiler or browser runtime.
Published npm packages already contain the built engine and need no build step.
The [consumer verification](https://github.com/aiscihub/cookieguard-ai/blob/989c3c33f97f9fe731672a34fae75002b11979b1/docs/CI_VALIDATION.md#independent-consumer-repository)
also packs this production build, checks that its tarballs match the published
release, and tests an offline installation outside the source checkout.

The CLI performs a bounded GET and observes Set-Cookie headers, including up to
five same-origin redirects. It does **not** execute JavaScript or log in. Use
Playwright for authenticated browser workflows. No outgoing Cookie or
Authorization headers are generated by the CLI.

| Option | Behavior |
| --- | --- |
| `--auth-cookie NAME` | Exact authentication-cookie name; repeat for multiple names. A missing expected name makes the audit incomplete. |
| `--fail-on high` | Minimum confirmed severity; choices: info, low, medium, high, critical. |
| `--format text\|json`, `--output FILE` | Value-free findings and metadata; JSON supports baselines. |
| `--input FILE` | Read a local cookie metadata array or legacy `{ "cookies": [...] }` export. Values are discarded after transient feature extraction; arbitrary fields are not copied. |
| `--allowed-samesite lax,strict` | Allowed explicitly declared values; add `none` for a reviewed cross-site flow. |
| `--require-explicit-samesite` | Treat observed absence as a medium policy violation. Store-only evidence remains unknown. |
| `--require-host-only` | Treat observed Domain sharing as a medium policy violation. |
| `--max-lifetime-days 30` | Maximum remaining client-cookie lifetime; violation severity is medium. |
| `--baseline FILE` | Compare compatible JSON reports for protection regressions. |
| `--timeout-ms 10000` | Total HTTP deadline; range 100–60000 ms. |
| `--allow-origin https://your-test-app.example` | Explicit authorization for that developer-controlled origin. Never authorize third-party services you do not control. |

Exit codes are **0** completed/pass, **1** completed/confirmed policy failure,
and **2** incomplete scan or invalid configuration. A pass means the observed
cookies passed the configured checks, not that the application is secure.

Only loopback addresses and exactly `localhost` are allowed by default. The
scanner rejects URL credentials, queries/fragments, cross-origin redirects,
remote private/special IPv4 addresses, and remote IPv6 targets. Nonlocal DNS is
pinned to a validated public IPv4 address for the scan. Request paths are never
printed. No public website is visited by the demo or tests.

## Quick start: Playwright

In an existing Playwright project using Node 24 or newer:

```bash
npm install --save-dev @aiscihub/cookieguard-playwright@0.4.0
```

To run this repository's demo tests from a full contributor installation:

```bash
npx --no-install playwright install chromium
npm run test:playwright
```

The example starts and stops its own loopback application. Stop any manually
running demo on port 3000 first. On Linux CI, use
`npx --no-install playwright install --with-deps chromium`.

Inside an ordinary Playwright test:

```js
import { test, expect } from '@playwright/test';
import { startCookieAudit, assertCookiePolicy } from '@aiscihub/cookieguard-playwright';

test('session-cookie policy', async ({ context, page }) => {
  const audit = startCookieAudit(context, {
    origins: ['http://127.0.0.1:3000'],
    policy: { authCookies: ['session_id'], failOn: 'high' },
  });
  try {
    await page.goto('http://127.0.0.1:3000/login');
    await page.getByRole('link', { name: 'Create secure demo session' }).click();
    await expect(page).toHaveURL(/\/secure$/);
    assertCookiePolicy(await audit.evaluate());
  } finally {
    audit.dispose();
  }
});
```

Replace the demo link with your existing sign-in steps and session assertions.
CookieGuard does not manage credentials. `evaluate()` stops collection; call it
after the awaited workflow. For already-authenticated pages use
`auditPage(page, { policy: { authCookies: ['session_id'] } })`. SameSite
declaration then remains unknown. See [the complete example](../examples/playwright)
and [API details](../packages/playwright/README.md).

The collector observes only configured origins but does not restrict the test's
network access. Use a controlled browser test with service workers blocked where
possible. It does not enable tracing, HAR, screenshots, or storage-state exports; Web
Storage is read in memory only to classify tokens.

Try the [opt-in fail/pass demonstrations](#watch-the-playwright-demo) to see the
real policy assertion fail after a successful login, then pass with HttpOnly.

### Session and Web Storage checks

Released in 0.3.0 for Playwright and for Browser Use (Python package `cookieguard`).
Name a protected URL
that answers anonymous requests with 401, 403, or a redirect and signed-in requests
with 2xx, and include the logout in the workflow:

```js
const audit = startCookieAudit(context, {
  origins: ['http://127.0.0.1:3000'],
  policy: { authCookies: ['session_id'], authStorageKeys: ['access_token'] },
  sessionProbe: { url: 'http://127.0.0.1:3000/account', requireLogout: true },
});
// ...sign in, then sign out...
assertCookiePolicy(await audit.evaluate());
```

- **CG010:** the session id a GET issued before login (unauthenticated at the probe URL)
  later became authenticated without a new id being issued.
- **CG011:** after logout deleted the session cookie, replaying the old id to the probe
  URL was still authenticated.
- **CG012:** a token-like value in `localStorage` or `sessionStorage` on an allowed origin.
  It is a review item unless the key is listed in `authStorageKeys`. Disable with `storage: false`.

The probe sends GET requests carrying only the configured authentication cookies, only
to that URL, from the test process; values never appear in results. Undecidable probes
make the audit INCOMPLETE, never PASS. Web Storage values are classified in memory and
discarded.

### Fail-closed gate in CI

`cookieGuardFixtures()` (0.3.0) runs this audit for every login test that takes the
`cookieGuard` fixture and writes value-free evidence; `cookieguard-ci gate` then blocks
the build unless each required test ran and passed, under the policy on the gate's own
command line. A skipped, filtered, or deleted test is INCOMPLETE. See the
[gate example](../examples/playwright-gate), including the repository protections it
needs (CODEOWNERS for the spec and workflow, a required status check, and a run ID).

## Quick start: GitHub Actions

This repository includes a [complete workflow](../.github/workflows/cookieguard-ci.yml)
that installs Node 24 and Chromium, tests the toolkit and packed npm consumers,
then exercises passing, deliberately failing, and incomplete Action audits.
After checking out your application and starting it on the runner, add this
audit step pinned to the released source commit:

```yaml
# Workflow permissions: contents: read
# In jobs.<job>.steps, after checkout and application startup:
- uses: aiscihub/cookieguard-ai/action@12a09fe322b135ac2a5aec45cae1f880b717575f # ci-v0.1.0
  with:
    target: http://127.0.0.1:3000/secure
    auth-cookies: session_id
    fail-on: high
```

The action creates a Step Summary and sanitized JSON artifact before enforcing
the exit status. Do not put credentials or tokens into inputs. The action
installs only production dependencies in its own checkout, so run contributor
tests before invoking `./action` locally. See [Action usage](../action/README.md).
The same release is available as `aiscihub/cookieguard-ai/action@ci-v0.1.0`.
Hosted Linux/Chromium tests and the Action's 0/1/2 outcomes and artifact uploads
have passed; see the [validation evidence](https://github.com/aiscihub/cookieguard-ai/blob/989c3c33f97f9fe731672a34fae75002b11979b1/docs/CI_VALIDATION.md).

## Supported checks

| Rule | Check | Default decision |
| --- | --- | --- |
| CG001 | Missing HttpOnly | High if authentication identity is confirmed |
| CG002 | Missing Secure | High if authentication identity is confirmed |
| CG003 | Explicit SameSite outside policy | Medium; does not prove CSRF |
| CG004 | Domain sharing | Review; medium with `requireHostOnly` |
| CG005 | Lifetime greater than configured maximum | Medium |
| CG006 | Invalid __Host-/__Secure- declaration | High with confirmed identity and unambiguous header evidence; browser rejection is kept separate |
| CG007 | Comparable protection regression | High; baseline is opt-in |
| CG008 | Candidate/unknown authentication role | Review only |
| CG009 | Missing/ambiguous evidence | Review only |
| CG010 | Session identifier not rotated at login | High; needs the opt-in session probe |
| CG011 | Session still valid after logout | High; needs the opt-in session probe and a logout in the workflow |
| CG012 | Token in localStorage or sessionStorage | Review; high for a configured `authStorageKeys` entry |

Use `--fail-on medium` to enforce medium policies. Missing flags on unconfirmed
cookies are review, never confirmed failures. Domain scope alone does not prove
subdomain takeover. A browser's effective SameSite does not establish that the
server explicitly declared it. Deletion headers are excluded from active checks.

## Architecture and original Chrome extension

The npm workspace contains `packages/core`, `packages/cli`,
`packages/playwright`, and `packages/mcp`. Build copies the existing engine from
`extension-standalone/engine.js`; feature extraction and rule classification
retain one source of truth. Its only source modification is a guarded Node
export. The popup, model, research results, and legacy Python backend stay intact.
CI uses its own conservative policy explanations, not the extension's attack
simulations or probability-based vulnerability gate.

Default classification is explicitly labeled `rule`. Optional local ONNX
classification preserves the existing model and feature order; it is always
triage, never identity proof, and errors never silently fall back. See
[core API and ONNX usage](../packages/core/README.md),
[architecture/audit](CI_ARCHITECTURE.md), and
[the original README](https://github.com/aiscihub/cookieguard-ai/blob/989c3c33f97f9fe731672a34fae75002b11979b1/docs/ORIGINAL_README.md).

To install the original standalone Chrome extension:

1. Download/clone this repository.
2. Open `chrome://extensions/` and enable **Developer mode**.
3. Select **Load unpacked**, then the `extension-standalone/` folder.
4. Visit a site you are authorized to inspect, open CookieGuard AI, and select
   **Scan Cookies**. The popup shows **AI Engine Ready** or **Rule-Based Mode**.

![Original CookieGuard extension](../resource/screenshot_3.0.png)

The [historical website report](https://aiscihub.github.io/cookieguard-ai/report.html),
original evaluation files in `models/`, and [legacy regression fixtures](../test/README.md)
are preserved. The superseded backend-dependent extension and its setup script
are available from the [version 2 release](https://github.com/aiscihub/cookieguard-ai/tree/v2.0.0).

## Evaluation and limitations

**CI policy validation:** [the validation record](https://github.com/aiscihub/cookieguard-ai/blob/989c3c33f97f9fe731672a34fae75002b11979b1/docs/CI_VALIDATION.md) records
local and hosted results and exact commands. The controlled benchmark is
reproducible with `npm run benchmark`.
It verifies known configurations, not real-world authentication detection.
There is no independently labeled real-world validation dataset for this release.

**Historical model research:** the original model was evaluated on synthetic
data. Its accuracy and precision figures remain in the
[archived research README](https://github.com/aiscihub/cookieguard-ai/blob/989c3c33f97f9fe731672a34fae75002b11979b1/docs/ORIGINAL_README.md)
and [model artifacts](../models). Those figures describe the research dataset;
they are separate from CI's policy-validation results and do not establish
real-world detection accuracy.

Main limits: explicit cookie identification is still needed for strict CI;
browser evidence cannot recover missed response headers; header scans cannot
prove browser acceptance; partitioned/ambiguous cookies receive conservative
review; no public-suffix analysis, exploit testing, CSRF-defense validation, or
server-side session-expiry measurement is performed. Chromium is the tested
browser for this initial release.

## Security and privacy

CI never serializes cookie values, raw Set-Cookie headers, request credentials,
legacy analysis contexts, or arbitrary exception messages. Values are used only
in memory for model features. Reports contain selected metadata and fixed
explanations. Classification and policy evaluation stay local. The 0.4.0
[usage-reporting pilot](USAGE_METRICS.md) defaults on and attempts one fixed event
per accepted audit invocation. The bundled token targets CookieGuard's US Cloud
project `735326`. Existing npm 0.3.0 installations remain unchanged until upgraded. Use `COOKIEGUARD_USAGE_METRICS=0`,
`DO_NOT_TRACK=1`, or an explicit API `false` to disable it. Downloads and imports
do not report. Events exclude cookie data and audit results, use a fresh random
invocation ID, and cannot measure unique users. Delivery is best effort and does
not affect audits.
The optional Node ONNX adapter disables ONNX runtime telemetry before loading it.
If your application initializes ONNX first, set `ORT_DISABLE_TELEMETRY=1` before
starting the process.

Cookie names, domains, and paths may themselves be sensitive; review reports
before sharing. The original extension's legacy JSON export includes cookie
values and is not a sanitized CI artifact. See [PRIVACY.md](../PRIVACY.md) and
[SECURITY.md](../SECURITY.md). Do not supply real storage-state exports as fixtures.

## Contributing and troubleshooting

```bash
npm ci
npx --no-install playwright install chromium
npm run release:check
```

- **Exit 2 / expected cookie missing:** the HTTP endpoint may not set the cookie
  until login or JavaScript runs. Use the Playwright collector around login.
- **SameSite unknown:** begin collection before the server response; do not
  replace unknown evidence with the browser's default.
- **Browser missing:** run the Playwright installation command above. On Linux,
  install its OS dependencies with `--with-deps`.
- **Port 3000 in use:** stop the manual demo before running Playwright tests.
- **TLS error:** use a trusted local certificate. There is no insecure-TLS bypass.
- **Nonlocal target refused:** use an exact authorized origin; private/special
  remote addresses and remote IPv6 remain unsupported in this version.
- **Sandbox blocks loopback/browser:** run tests in a development environment
  permitted to bind loopback ports and launch Chromium.
- **Module missing after production-only install:** run `npm run build`; restore
  dev dependencies with `npm ci` before running tests.

See [CONTRIBUTING.md](../CONTRIBUTING.md), [release notes](../CHANGELOG.md), and
[release procedure](../CONTRIBUTING.md#pull-requests-and-releases). License: [MIT](../LICENSE).
