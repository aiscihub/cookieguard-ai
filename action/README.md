# CookieGuard composite Action

Composite action for a developer-controlled app, available in the
[v0.1.0 public beta](https://github.com/aiscihub/cookieguard-ai/releases/tag/ci-v0.1.0).
No GitHub token is used by CookieGuard. Checkout needs only
`permissions: { contents: read }`. Intended for GitHub-hosted Linux; Enterprise
artifact compatibility is unverified.

After checkout and application startup:

```yaml
- uses: aiscihub/cookieguard-ai/action@12a09fe322b135ac2a5aec45cae1f880b717575f # ci-v0.1.0
  with:
    target: http://127.0.0.1:3000/secure
    auth-cookies: session_id
    fail-on: high
    upload-report: 'true'
    artifact-name: cookieguard-report
```

`auth-cookies` and `allow-origins` are comma-separated lists. `allow-origins`
defaults to empty (loopback only). Never pass tokens/passwords in URLs or inputs.
`upload-report: 'false'` retains the summary without artifact upload. Use distinct
artifact names for multiple invocations.

The action sets up Node 24, installs production-only dependencies with scripts
disabled, and builds the engine adapter. It scans headers, writes owner-readable
JSON in a fresh runner-temp directory, appends an escaped summary, uploads only
that generated file with seven-day retention, then enforces the status. No
user-supplied artifact path is accepted. Outputs: `exit-code` (0/1/2), `report-path`.
Inputs enter via environment variables, never shell interpolation.

The 0.4.0 [usage-reporting pilot](../docs/USAGE_METRICS.md) defaults on in this
source checkout. Each accepted audit attempts one event to CookieGuard's PostHog
US Cloud project `735326`, reported as package `cookieguard-ci` and integration
`github-action`. It includes fixed package/version/integration fields, a fresh
invocation ID, and fixed privacy controls, without audit data. Delivery is best
effort and never changes audit results. The pinned historical Action release above
is unchanged; this behavior is available from the `cookieguard-v0.4.0` source tag.
Disable reporting on the Action step:

```yaml
  env:
    COOKIEGUARD_USAGE_METRICS: '0' # Alternatively, DO_NOT_TRACK: '1'
```

When developing in this repository, run contributor tests before invoking
`./action`: its production install removes dev dependencies from its own checkout.
To use a local source copy, check the complete source tree out into a subdirectory
and use `./that-directory/action`.

The release tag is `aiscihub/cookieguard-ai/action@ci-v0.1.0`; the example above
pins its immutable source commit, `12a09fe322b135ac2a5aec45cae1f880b717575f`.
See [the workflow](../.github/workflows/cookieguard-ci.yml) for a complete example
including all three expected exit outcomes. Local tests verify reports, summaries,
outputs, and sentinel non-disclosure. Hosted Linux setup, upload, and enforcement
have passed; see [validation evidence](https://github.com/aiscihub/cookieguard-ai/blob/989c3c33f97f9fe731672a34fae75002b11979b1/docs/CI_VALIDATION.md).
