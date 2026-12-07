# Dataset refresh report: 2026-12-07

**Candidate artifacts only. Every model release requires human approval.**

Tranco list: 8PN5V. Attempted sites: 10000; visited sites: 7475; usable sites: 329; labeled cookies: 9054.

## 1. Gates

| Gate | Result | Evidence |
|---|---|---|
| No regression | PASS | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": 0.09878322587878455, "production-v1": 0.17405182130566635}} |
| Unseen names | FAIL | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": 0.008334684021441545, "production-v1": -0.011605131373987842}} |
| Canaries | PASS | npm test with candidate preload; real Browser Use candidate bridge: FAIL CG001 / PASS |
| Parity | PASS | ONNX versus scikit-learn <= 1e-5 on 1000 rows; {"maxAbsoluteDifference": 4.627639760279578e-07} |
| Privacy | PASS | every included shard passed its own cross-scan and structural check |
| Coverage | PASS | excluded reserved sites / frame <= 25%; at least one included shard; {"evidenceValid": true, "excludedRate": 0.0, "excludedSites": 0, "includedSites": 10000, "plannedSites": 10000} |
| Health | PASS | usable / visited >= 1.5%; robots response/protocol failures / attempted <= 20%; {"attemptedSites": 10000, "robotsAvailabilityPassed": true, "robotsUnavailableDefinition": "robotsStatus server-error, redirect-limit, too-large, or network-error; each site counted once", "robotsUnavailableRate": 0.0281, "robotsUnavailableSites": 281, "unreachableOrTlsDefinition": "unreachable plus tls-error; study navigation-failed equivalent; reported only, no gate", "unreachableOrTlsRate": 0.2052, "unreachableOrTlsSites": 2052, "usableSiteYield": 0.044013377926421404, "usableSites": 329, "visitedSites": 7475, "yieldPassed": true} |

## 2. Evaluation

Tracker is the positive class. Intervals are 95% site-cluster bootstrap intervals from 1,000 seeded draws. Paired differences use the same sampled sites. Unseen comparisons use rows unseen to both methods. An interval is unavailable if fewer than 950 draws define the metric or fewer than two sites are available.

| Method | Subset | Rows | Sites | Balanced accuracy | Precision | Recall |
|---|---|---:|---:|---|---|---|
| candidate | natural | 9054 | 329 | 84.56% [82.73, 86.23] | 92.51% [90.91, 93.87] | 94.78% [93.70, 95.77] |
| candidate | unseenNames | 279 | 107 | 63.05% [55.26, 70.67] | 66.67% [50.00, 81.82] | 45.31% [33.93, 56.58] |
| production-rules | natural | 9054 | 329 | 72.81% [70.38, 75.07] | 93.29% [91.34, 94.76] | 60.05% [55.87, 63.95] |
| production-rules | unseenNames | 9054 | 329 | 72.81% [70.38, 75.07] | 93.29% [91.34, 94.76] | 60.05% [55.87, 63.95] |
| production-v1 | natural | 9054 | 329 | 65.42% [64.34, 66.45] | 86.44% [84.30, 88.21] | 64.78% [63.52, 65.98] |
| production-v1 | unseenNames | 8234 | 325 | 64.26% [63.09, 65.33] | 85.30% [82.83, 87.33] | 62.45% [61.06, 63.66] |
| study-N1-C2 | natural | 9054 | 329 | 82.01% [80.39, 83.66] | 91.23% [89.49, 92.82] | 94.26% [93.34, 95.12] |
| study-N1-C2 | unseenNames | 631 | 166 | 65.43% [60.31, 70.30] | 67.35% [59.43, 74.04] | 68.36% [60.53, 74.36] |

### Paired candidate differences

| Baseline | Subset | Rows | Balanced accuracy difference |
|---|---|---:|---|
| production-rules | natural | 9054 | 11.76% [9.88, 13.91] |
| production-rules | unseenNames | 279 | 9.78% [0.83, 17.94] |
| production-v1 | natural | 9054 | 19.14% [17.41, 20.85] |
| production-v1 | unseenNames | 279 | 6.85% [-1.16, 14.98] |
| study-N1-C2 | natural | 9054 | 2.56% [1.64, 3.44] |
| study-N1-C2 | unseenNames | 278 | -2.33% [-7.13, 2.23] |

### Lookup and declaration disagreement

| Method | Lookup hits | Hit rate | Hit accuracy | Disagreements |
|---|---:|---|---|---:|
| candidate | 8767 | 96.83% | 90.90% | 798 |
| production-rules | 0 | 0.00% | N/A | 0 |
| production-v1 | 0 | 0.00% | N/A | 0 |
| study-N1-C2 | 8396 | 92.73% | 90.44% | 803 |

Normalized names with conflicting site labels: 182.

## 3. Crawl and privacy

| Status | Sites |
|---|---:|
| blocked | 1034 |
| consent-api-failed | 1 |
| consent-api-missing | 7 |
| declaration-failed | 7 |
| navigation-failed | 105 |
| no-matched-labeled-cookie | 20 |
| no-supported-cmp | 5873 |
| no-usable-declaration | 55 |
| redirect-outside-frame | 43 |
| reload-failed | 1 |
| robots-disallowed | 195 |
| robots-unavailable | 2330 |
| usable | 329 |

### Shard exclusions

Included sites: 10000; excluded reserved sites: 0 / 10000.

Publication requires at most 25% excluded sites. Health uses included shards only. Excluded payloads are removed before the deliverable audit and upload.

| Excluded shard | Reserved sites | Reason code |
|---|---:|---|
| None | 0 | — |


### Coverage and Health

| Measure | Count | Rate | Rule |
|---|---:|---:|---|
| Usable / visited | 329 / 7475 | 4.40% | At least 1.5% |
| Robots response/protocol failures / attempted | 281 / 10000 | 2.81% | At most 20% |
| Unreachable + TLS / attempted | 2052 / 10000 | 20.52% | Report only; no gate |

Visited means robots permitted an origin and document navigation started. The 20% cap counts only server-error, redirect-limit, too-large, and network-error, once per site. Unreachable plus tls-error is the study navigation-failed equivalent and has no gate. Counts use the final robots outcome after any HTTP fallback.

| CMP family | Attempted sites |
|---|---:|
| Cookiebot | 158 |
| OneTrust | 299 |
| None | 9543 |

| Robots status | Sites |
|---|---:|
| absent-4xx | 1436 |
| allowed | 6035 |
| disallowed | 196 |
| network-error | 162 |
| not-checked | 0 |
| redirect-limit | 15 |
| server-error | 55 |
| tls-error | 188 |
| too-large | 49 |
| unreachable | 1864 |

Visited but not recorded: 0. These count as attempted; their document/robots outcomes are unknown and they are never revisited.

Monthly releases are not directly comparable with the November 2026 study crawl: this crawler identifies itself as CookieGuardResearch/1.0, while the study used a Chrome user agent. Hosted Actions runs also originate from datacenter addresses. Consent managers may treat these requests differently; the hosted pilot measures their effect on yield.


No site is revisited. A site with an unverifiable robots policy is skipped conservatively. All shards run at concurrency 4 with a 30-second site cap. Cookies remain in memory; no browser traces, screenshots, storage-state files, page text, or raw exceptions are exported.

Privacy receipts record the frozen crawler's incremental cross-scan: strings of at least 8 characters, with independently observed cookie names, domains, and numeric coincidences accounted for. Short strings are protected by fixed schemas and exclusion of contents fields. Grep is an additional check, not proof that arbitrary unknown secrets are impossible.

## 4. Training and provenance

Training rows: 340543; normalized names: 11768; threshold: 0.46. No current-period refresh rows enter training or lookup construction.

C2: 150 trees, depth 12, minimum split 5, minimum leaf 2, balanced weights, random state 42. Threshold selection holds out normalized names using the release-period seed, then refits on historical rows only.

The v1 unseen-name membership conservatively includes all names in the supplied production training source (including validation); its exact historical fit membership was not recorded. Website declarations are proxy labels, and Cookiebot/OneTrust coverage is not representative of all websites.

Model SHA-256: 682f3d4e0239c4a20fe7f5aeca5886e3245e8654c5c341417d73573dbef108c5

Lookup SHA-256: c70e606f0c6ef09ad25a4b0e470947abfda7caf569fc763a94478a0dcb5a6c5a

Dataset SHA-256: a65e0c29369faed10b298fa43efa7c35639a969f9da679648363a44eb954afc6

## 5. Validation evidence

npm test: 107 tests; passed=True. Both real Browser Use scenarios invoke the candidate model. The test adapter is isolated from the shipped bridge.

The included crawl data uses 16 shards. A separate browser fixture exercises a usable Cookiebot declaration, consent, reload, 38-feature extraction, and content exclusion without any public requests. Fixture results are not added to the dataset or its yield.

See privacy-audit.json for the SHA-256 output inventory and grep-proof.txt for actual zero-match checks. The privacy audit is run after this report is written.

## 6. Decision

No model PR is eligible.
Package defaults are unchanged. No package publication is performed.
