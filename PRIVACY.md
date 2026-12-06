# Privacy Policy

CookieGuard AI is designed with a privacy-first architecture.  
All analysis is performed locally on the user's device.

## CookieGuard CI

CI reads cookie values only transiently to compute the original engine's numeric
features. Values, raw Set-Cookie headers, credentials, arbitrary error messages,
and legacy nested analysis contexts never enter CI reports. Output uses an
allowlist of metadata and fixed evidence explanations. Files written by the CLI
are owner-readable. CI creates no storage-state exports, traces, HAR, or screenshots.
Default CLI scanning sends no cookies or authorization headers. Instrumented
integrations enable minimal usage reporting by default, with opt-outs described below.

Playwright continues making the application's normal authenticated requests;
CookieGuard is a passive local observer and adds no transmission of values. The
optional Node ONNX adapter sets `ORT_DISABLE_TELEMETRY=1` before loading the
runtime. Applications loading ONNX independently must set this at process startup.
JavaScript memory is garbage-collected, not securely erased. Cookie names, domains,
and paths can themselves identify an application: review metadata before sharing
reports or uploading artifacts. The example Action retains sanitized reports for
seven days, and upload can be disabled.

## Usage reporting and opt-outs

The 0.4.0 [PostHog pilot](docs/USAGE_METRICS.md) enables reporting by default
and attempts one event per accepted audit invocation. Its bundled public token
targets CookieGuard's US Cloud project `735326`. Downloading, installing, or
importing a package creates no event. Direct core evaluation does not report
automatically. Version 0.4.0 is [published on npm and PyPI](https://github.com/aiscihub/cookieguard-ai/blob/989c3c33f97f9fe731672a34fae75002b11979b1/docs/RELEASE_0.4.0.md);
existing 0.3.0 installations and past downloads are unchanged until an upgrade.

The event contains the package, package version, integration, schema version,
event name, public ingestion token, a fresh random invocation UUID, and fixed
properties disabling person-profile processing and GeoIP and replacing the event
IP with `0.0.0.0`. It includes no cookie data, URLs, audit results, prompts, errors,
or stable user/installation identifier. Counts describe reported invocations.

Set `COOKIEGUARD_USAGE_METRICS=0` or `DO_NOT_TRACK=1` before starting the process to
force reporting off, including when an API setting enables it. The API settings
`usage_metrics=False` (Python), `usageMetrics: false`
(Playwright/MCP startup), or `enabled: false` (direct core helper) also disable
reporting. Omitted settings, Python `None`, and JavaScript `null` follow the
environment/default. Delivery is best effort, with bounded queues/timeouts and
no retries or persistent telemetry files. It does not affect security decisions.
Counts describe reported invocations, not unique users or installs.

The PostHog project must discard client
IPs and disable GeoIP enrichment before collection. Its network infrastructure
still receives a source IP; these controls do not promise transport anonymity or
the absence of provider logs. See the guide for the exact payload and controls.

## Legacy extension boundary

The original extension is preserved. Its manual **Export Cookies as JSON** path
in `popup.js` includes raw cookie values, and `analyzeAllCookies()` returns values
in memory. Do not treat that legacy export as a sanitized CI report or commit it
as a fixture. CI does not call those export functions and strips legacy fields
when importing observations. Caller-enabled Playwright traces and application
logs are outside CookieGuard CI's control. The commitments below describe local
analysis; the legacy export is an explicit exception to metadata-only storage.

## What Data Is Accessed

CookieGuard reads cookie metadata available through the browser, including:

- Cookie name
- Domain
- Path
- Expiration
- Secure flag
- HttpOnly flag
- SameSite attribute

## What Data Is NOT Collected

- CI does not store or transmit raw cookie values; see the legacy export exception above.
- Authentication tokens are never exfiltrated.
- No browsing history is logged.
- Usage events exclude audit content and persistent identifiers; the
  receiving provider's transport boundary is described above.

## Local Processing

- All classification and risk scoring occurs on-device.
- The Python backend runs locally at `localhost`.
- No remote API calls are required for analysis.

## Data Storage

- CI persists only requested, sanitized metadata reports. The legacy manual export is described above.
- Analysis results are displayed in-session only.
- The legacy browser extension includes no analytics tracking. Usage reporting in
  instrumented integrations defaults on, can be disabled, and stores no local identity.

## User Control

Users can:

- Disable the extension at any time.
- Disable integration usage reporting with either forced opt-out above.
- Inspect the open-source code.
- Modify or remove local backend components.

## Security Philosophy

CookieGuard is built to reduce identity theft risk while minimizing data exposure.  
The system follows the principle of least privilege and metadata-only inspection.

If you discover any privacy-related issue, please report it responsibly (see SECURITY.md).
