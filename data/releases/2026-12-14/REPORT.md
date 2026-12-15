# Dataset refresh report: 2026-12-14

**Candidate artifacts only. Every model release requires human approval.**

Tranco list: 8PNXV. Attempted sites: 9375; visited sites: 6950; usable sites: 217; labeled cookies: 4897.

## 1. Gates

| Gate | Result | Evidence |
|---|---|---|
| No regression | PASS | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": 0.13000680052637387, "production-v1": 0.1715892244241219}} |
| Unseen names | FAIL | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": -0.08738620699077741, "production-v1": -0.21391027071247948}} |
| Canaries | PASS | npm test with candidate preload; real Browser Use candidate bridge: FAIL CG001 / PASS |
| Parity | PASS | ONNX versus scikit-learn <= 1e-5 on 1000 rows; {"maxAbsoluteDifference": 4.106218485233626e-07} |
| Privacy | PASS | every included shard passed its own cross-scan and structural check |
| Coverage | PASS | excluded reserved sites / frame <= 25%; at least one included shard; {"evidenceValid": true, "excludedRate": 0.0625, "excludedSites": 625, "includedSites": 9375, "plannedSites": 10000} |
| Health | PASS | usable / visited >= 1.5%; robots response/protocol failures / attempted <= 20%; {"attemptedSites": 9375, "robotsAvailabilityPassed": true, "robotsUnavailableDefinition": "robotsStatus server-error, redirect-limit, too-large, or network-error; each site counted once", "robotsUnavailableRate": 0.030826666666666665, "robotsUnavailableSites": 289, "unreachableOrTlsDefinition": "unreachable plus tls-error; study navigation-failed equivalent; reported only, no gate", "unreachableOrTlsRate": 0.21098666666666666, "unreachableOrTlsSites": 1978, "usableSiteYield": 0.031223021582733813, "usableSites": 217, "visitedSites": 6950, "yieldPassed": true} |

## 2. Evaluation

Tracker is the positive class. Intervals are 95% site-cluster bootstrap intervals from 1,000 seeded draws. Paired differences use the same sampled sites. Unseen comparisons use rows unseen to both methods. An interval is unavailable if fewer than 950 draws define the metric or fewer than two sites are available.

| Method | Subset | Rows | Sites | Balanced accuracy | Precision | Recall |
|---|---|---:|---:|---|---|---|
| candidate | natural | 4897 | 217 | 85.38% [83.41, 87.29] | 91.29% [89.17, 93.16] | 94.00% [92.35, 95.31] |
| candidate | unseenNames | 160 | 67 | 56.15% [49.18, 63.73] | 64.29% [28.57, 92.87] | 16.98% [5.40, 31.96] |
| production-rules | natural | 4897 | 217 | 69.83% [66.70, 72.82] | 91.34% [88.44, 93.67] | 52.56% [46.94, 57.80] |
| production-rules | unseenNames | 4897 | 217 | 69.83% [66.70, 72.82] | 91.34% [88.44, 93.67] | 52.56% [46.94, 57.80] |
| production-v1 | natural | 4897 | 217 | 66.38% [64.95, 67.93] | 84.26% [81.47, 86.70] | 63.49% [61.91, 64.97] |
| production-v1 | unseenNames | 4352 | 215 | 64.96% [63.40, 66.35] | 82.38% [79.07, 85.22] | 60.17% [58.11, 62.00] |
| study-N1-C2 | natural | 4897 | 217 | 82.04% [80.21, 84.13] | 89.26% [86.54, 91.61] | 93.12% [91.71, 94.24] |
| study-N1-C2 | unseenNames | 340 | 109 | 62.75% [55.23, 70.10] | 56.29% [41.94, 70.63] | 63.51% [51.26, 74.51] |

### Paired candidate differences

| Baseline | Subset | Rows | Balanced accuracy difference |
|---|---|---:|---|
| production-rules | natural | 4897 | 15.55% [13.00, 18.25] |
| production-rules | unseenNames | 160 | -2.36% [-8.74, 3.21] |
| production-v1 | natural | 4897 | 19.00% [17.16, 20.99] |
| production-v1 | unseenNames | 160 | -9.02% [-21.39, 2.56] |
| study-N1-C2 | natural | 4897 | 3.33% [1.90, 4.93] |
| study-N1-C2 | unseenNames | 160 | -1.13% [-14.50, 8.74] |

### Lookup and declaration disagreement

| Method | Lookup hits | Hit rate | Hit accuracy | Disagreements |
|---|---:|---|---|---:|
| candidate | 4728 | 96.55% | 89.91% | 477 |
| production-rules | 0 | 0.00% | N/A | 0 |
| production-v1 | 0 | 0.00% | N/A | 0 |
| study-N1-C2 | 4538 | 92.67% | 88.96% | 501 |

Normalized names with conflicting site labels: 134.

## 3. Crawl and privacy

| Status | Sites |
|---|---:|
| blocked | 1058 |
| consent-api-missing | 86 |
| declaration-failed | 11 |
| navigation-failed | 59 |
| no-matched-labeled-cookie | 10 |
| no-supported-cmp | 5414 |
| no-usable-declaration | 55 |
| redirect-outside-frame | 31 |
| reload-failed | 1 |
| robots-disallowed | 168 |
| robots-unavailable | 2265 |
| usable | 217 |

### Shard exclusions

Included sites: 9375; excluded reserved sites: 625 / 10000.

Publication requires at most 25% excluded sites. Health uses included shards only. Excluded payloads are removed before the deliverable audit and upload.

| Excluded shard | Reserved sites | Reason code |
|---|---:|---|
| 10 | 625 | privacy-rejected |


### Coverage and Health

| Measure | Count | Rate | Rule |
|---|---:|---:|---|
| Usable / visited | 217 / 6950 | 3.12% | At least 1.5% |
| Robots response/protocol failures / attempted | 289 / 9375 | 3.08% | At most 20% |
| Unreachable + TLS / attempted | 1978 / 9375 | 21.10% | Report only; no gate |

Visited means robots permitted an origin and document navigation started. The 20% cap counts only server-error, redirect-limit, too-large, and network-error, once per site. Unreachable plus tls-error is the study navigation-failed equivalent and has no gate. Counts use the final robots outcome after any HTTP fallback.

| CMP family | Attempted sites |
|---|---:|
| Cookiebot | 122 |
| OneTrust | 279 |
| None | 8974 |

| Robots status | Sites |
|---|---:|
| absent-4xx | 1360 |
| allowed | 5580 |
| disallowed | 168 |
| network-error | 162 |
| not-checked | 0 |
| redirect-limit | 15 |
| server-error | 68 |
| tls-error | 196 |
| too-large | 44 |
| unreachable | 1782 |

Visited but not recorded: 0. These count as attempted; their document/robots outcomes are unknown and they are never revisited.

Monthly releases are not directly comparable with the November 2026 study crawl: this crawler identifies itself as CookieGuardResearch/1.0, while the study used a Chrome user agent. Hosted Actions runs also originate from datacenter addresses. Consent managers may treat these requests differently; the hosted pilot measures their effect on yield.


No site is revisited. A site with an unverifiable robots policy is skipped conservatively. All shards run at concurrency 4 with a 30-second site cap. Cookies remain in memory; no browser traces, screenshots, storage-state files, page text, or raw exceptions are exported.

Privacy receipts record the frozen crawler's incremental cross-scan: strings of at least 8 characters, with independently observed cookie names, domains, and numeric coincidences accounted for. Short strings are protected by fixed schemas and exclusion of contents fields. Grep is an additional check, not proof that arbitrary unknown secrets are impossible.

## 4. Training and provenance

Training rows: 349597; normalized names: 12071; threshold: 0.70. No current-period refresh rows enter training or lookup construction.

C2: 150 trees, depth 12, minimum split 5, minimum leaf 2, balanced weights, random state 42. Threshold selection holds out normalized names using the release-period seed, then refits on historical rows only.

The v1 unseen-name membership conservatively includes all names in the supplied production training source (including validation); its exact historical fit membership was not recorded. Website declarations are proxy labels, and Cookiebot/OneTrust coverage is not representative of all websites.

Model SHA-256: 422459d3240c0efda92bfab75aadeecfb473951651bb018d1b0896cb44a2a27c

Lookup SHA-256: 0ad1322ab3e1e997e06c823d396b1c4aee6ffafbff212a362e98c8d73c0ea9f1

Dataset SHA-256: 7b2d7eec95940b36211fad26b501adbcc270446cfae024fc4912f32a17b3421c

## 5. Validation evidence

npm test: 107 tests; passed=True. Both real Browser Use scenarios invoke the candidate model. The test adapter is isolated from the shipped bridge.

The included crawl data uses 15 shards. A separate browser fixture exercises a usable Cookiebot declaration, consent, reload, 38-feature extraction, and content exclusion without any public requests. Fixture results are not added to the dataset or its yield.

See privacy-audit.json for the SHA-256 output inventory and grep-proof.txt for actual zero-match checks. The privacy audit is run after this report is written.

## 6. Decision

No model PR is eligible.
Package defaults are unchanged. No package publication is performed.
