# Dataset refresh report: 2026-12-21

**Candidate artifacts only. Every model release requires human approval.**

Tranco list: LGNZ4. Attempted sites: 10000; visited sites: 7416; usable sites: 297; labeled cookies: 7602.

## 1. Gates

| Gate | Result | Evidence |
|---|---|---|
| No regression | PASS | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": 0.1176979067070431, "production-v1": 0.1895016368486225}} |
| Unseen names | FAIL | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": 0.0044397556447200925, "production-v1": -0.04539106728705393}} |
| Canaries | PASS | npm test with candidate preload; real Browser Use candidate bridge: FAIL CG001 / PASS |
| Parity | PASS | ONNX versus scikit-learn <= 1e-5 on 1000 rows; {"maxAbsoluteDifference": 5.012568000742346e-07} |
| Privacy | PASS | every included shard passed its own cross-scan and structural check |
| Coverage | PASS | excluded reserved sites / frame <= 25%; at least one included shard; {"evidenceValid": true, "excludedRate": 0.0, "excludedSites": 0, "includedSites": 10000, "plannedSites": 10000} |
| Health | PASS | usable / visited >= 1.5%; robots response/protocol failures / attempted <= 20%; {"attemptedSites": 10000, "robotsAvailabilityPassed": true, "robotsUnavailableDefinition": "robotsStatus server-error, redirect-limit, too-large, or network-error; each site counted once", "robotsUnavailableRate": 0.0293, "robotsUnavailableSites": 293, "unreachableOrTlsDefinition": "unreachable plus tls-error; study navigation-failed equivalent; reported only, no gate", "unreachableOrTlsRate": 0.2094, "unreachableOrTlsSites": 2094, "usableSiteYield": 0.04004854368932039, "usableSites": 297, "visitedSites": 7416, "yieldPassed": true} |

## 2. Evaluation

Tracker is the positive class. Intervals are 95% site-cluster bootstrap intervals from 1,000 seeded draws. Paired differences use the same sampled sites. Unseen comparisons use rows unseen to both methods. An interval is unavailable if fewer than 950 draws define the metric or fewer than two sites are available.

| Method | Subset | Rows | Sites | Balanced accuracy | Precision | Recall |
|---|---|---:|---:|---|---|---|
| candidate | natural | 7602 | 297 | 85.92% [84.29, 87.47] | 91.74% [89.99, 93.28] | 94.69% [93.33, 95.82] |
| candidate | unseenNames | 257 | 97 | 69.32% [61.22, 76.93] | 61.22% [42.11, 76.93] | 48.39% [31.43, 63.65] |
| production-rules | natural | 7602 | 297 | 72.07% [69.33, 74.55] | 92.17% [89.80, 93.92] | 57.16% [52.21, 61.30] |
| production-rules | unseenNames | 7602 | 297 | 72.07% [69.33, 74.55] | 92.17% [89.80, 93.92] | 57.16% [52.21, 61.30] |
| production-v1 | natural | 7602 | 297 | 65.39% [64.28, 66.43] | 83.68% [81.16, 85.68] | 64.53% [63.28, 65.64] |
| production-v1 | unseenNames | 6898 | 297 | 64.14% [62.95, 65.22] | 82.19% [79.11, 84.55] | 61.79% [60.17, 63.07] |
| study-N1-C2 | natural | 7602 | 297 | 82.36% [80.75, 84.04] | 89.63% [87.51, 91.41] | 93.82% [92.78, 94.76] |
| study-N1-C2 | unseenNames | 519 | 147 | 66.30% [60.82, 71.32] | 51.00% [41.34, 59.91] | 69.02% [61.18, 76.15] |

### Paired candidate differences

| Baseline | Subset | Rows | Balanced accuracy difference |
|---|---|---:|---|
| production-rules | natural | 7602 | 13.85% [11.77, 16.13] |
| production-rules | unseenNames | 257 | 8.21% [0.44, 16.87] |
| production-v1 | natural | 7602 | 20.53% [18.95, 22.20] |
| production-v1 | unseenNames | 256 | 1.96% [-4.54, 8.04] |
| study-N1-C2 | natural | 7602 | 3.56% [2.50, 4.60] |
| study-N1-C2 | unseenNames | 256 | -6.19% [-12.44, -0.97] |

### Lookup and declaration disagreement

| Method | Lookup hits | Hit rate | Hit accuracy | Disagreements |
|---|---:|---|---|---:|
| candidate | 7329 | 96.41% | 90.34% | 708 |
| production-rules | 0 | 0.00% | N/A | 0 |
| production-v1 | 0 | 0.00% | N/A | 0 |
| study-N1-C2 | 7060 | 92.87% | 89.32% | 754 |

Normalized names with conflicting site labels: 160.

## 3. Crawl and privacy

| Status | Sites |
|---|---:|
| blocked | 1170 |
| consent-api-missing | 1 |
| declaration-failed | 13 |
| navigation-failed | 75 |
| no-matched-labeled-cookie | 7 |
| no-supported-cmp | 5748 |
| no-usable-declaration | 62 |
| redirect-outside-frame | 35 |
| reload-failed | 2 |
| robots-disallowed | 204 |
| robots-unavailable | 2386 |
| usable | 297 |

### Shard exclusions

Included sites: 10000; excluded reserved sites: 0 / 10000.

Publication requires at most 25% excluded sites. Health uses included shards only. Excluded payloads are removed before the deliverable audit and upload.

| Excluded shard | Reserved sites | Reason code |
|---|---:|---|
| None | 0 | — |


### Coverage and Health

| Measure | Count | Rate | Rule |
|---|---:|---:|---|
| Usable / visited | 297 / 7416 | 4.00% | At least 1.5% |
| Robots response/protocol failures / attempted | 293 / 10000 | 2.93% | At most 20% |
| Unreachable + TLS / attempted | 2094 / 10000 | 20.94% | Report only; no gate |

Visited means robots permitted an origin and document navigation started. The 20% cap counts only server-error, redirect-limit, too-large, and network-error, once per site. Unreachable plus tls-error is the study navigation-failed equivalent and has no gate. Counts use the final robots outcome after any HTTP fallback.

| CMP family | Attempted sites |
|---|---:|
| Cookiebot | 110 |
| OneTrust | 298 |
| None | 9592 |

| Robots status | Sites |
|---|---:|
| absent-4xx | 1380 |
| allowed | 6028 |
| disallowed | 205 |
| network-error | 141 |
| not-checked | 0 |
| redirect-limit | 17 |
| server-error | 86 |
| tls-error | 198 |
| too-large | 49 |
| unreachable | 1896 |

Visited but not recorded: 0. These count as attempted; their document/robots outcomes are unknown and they are never revisited.

Monthly releases are not directly comparable with the November 2026 study crawl: this crawler identifies itself as CookieGuardResearch/1.0, while the study used a Chrome user agent. Hosted Actions runs also originate from datacenter addresses. Consent managers may treat these requests differently; the hosted pilot measures their effect on yield.


No site is revisited. A site with an unverifiable robots policy is skipped conservatively. All shards run at concurrency 4 with a 30-second site cap. Cookies remain in memory; no browser traces, screenshots, storage-state files, page text, or raw exceptions are exported.

Privacy receipts record the frozen crawler's incremental cross-scan: strings of at least 8 characters, with independently observed cookie names, domains, and numeric coincidences accounted for. Short strings are protected by fixed schemas and exclusion of contents fields. Grep is an additional check, not proof that arbitrary unknown secrets are impossible.

## 4. Training and provenance

Training rows: 354494; normalized names: 12243; threshold: 0.50. No current-period refresh rows enter training or lookup construction.

C2: 150 trees, depth 12, minimum split 5, minimum leaf 2, balanced weights, random state 42. Threshold selection holds out normalized names using the release-period seed, then refits on historical rows only.

The v1 unseen-name membership conservatively includes all names in the supplied production training source (including validation); its exact historical fit membership was not recorded. Website declarations are proxy labels, and Cookiebot/OneTrust coverage is not representative of all websites.

Model SHA-256: 09952cb50a0125dbf40132b8c462200b7eca02fc51c30963f9054e03e804baf2

Lookup SHA-256: 15d63ce3c4c3af2b1aff168d2af42915b01554e3476b4df2ba958e93c5e3d158

Dataset SHA-256: a68a1ffa8d4cecdfd4ed3d9ccf6e9c8f282e466461dd7193fa017830f1790048

## 5. Validation evidence

npm test: 107 tests; passed=True. Both real Browser Use scenarios invoke the candidate model. The test adapter is isolated from the shipped bridge.

The included crawl data uses 16 shards. A separate browser fixture exercises a usable Cookiebot declaration, consent, reload, 38-feature extraction, and content exclusion without any public requests. Fixture results are not added to the dataset or its yield.

See privacy-audit.json for the SHA-256 output inventory and grep-proof.txt for actual zero-match checks. The privacy audit is run after this report is written.

## 6. Decision

No model PR is eligible.
Package defaults are unchanged. No package publication is performed.
