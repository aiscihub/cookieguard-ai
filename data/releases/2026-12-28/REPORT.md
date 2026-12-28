# Dataset refresh report: 2026-12-28

**Candidate artifacts only. Every model release requires human approval.**

Tranco list: X8LJN. Attempted sites: 9375; visited sites: 6972; usable sites: 255; labeled cookies: 5681.

## 1. Gates

| Gate | Result | Evidence |
|---|---|---|
| No regression | PASS | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": 0.1293800501596162, "production-v1": 0.19066747733859685}} |
| Unseen names | FAIL | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": -0.05818671162636019, "production-v1": -0.18622672508214688}} |
| Canaries | PASS | npm test with candidate preload; real Browser Use candidate bridge: FAIL CG001 / PASS |
| Parity | PASS | ONNX versus scikit-learn <= 1e-5 on 1000 rows; {"maxAbsoluteDifference": 4.039679646350436e-07} |
| Privacy | PASS | every included shard passed its own cross-scan and structural check |
| Coverage | PASS | excluded reserved sites / frame <= 25%; at least one included shard; {"evidenceValid": true, "excludedRate": 0.0625, "excludedSites": 625, "includedSites": 9375, "plannedSites": 10000} |
| Health | PASS | usable / visited >= 1.5%; robots response/protocol failures / attempted <= 20%; {"attemptedSites": 9375, "robotsAvailabilityPassed": true, "robotsUnavailableDefinition": "robotsStatus server-error, redirect-limit, too-large, or network-error; each site counted once", "robotsUnavailableRate": 0.028906666666666667, "robotsUnavailableSites": 271, "unreachableOrTlsDefinition": "unreachable plus tls-error; study navigation-failed equivalent; reported only, no gate", "unreachableOrTlsRate": 0.20885333333333334, "unreachableOrTlsSites": 1958, "usableSiteYield": 0.03657487091222031, "usableSites": 255, "visitedSites": 6972, "yieldPassed": true} |

## 2. Evaluation

Tracker is the positive class. Intervals are 95% site-cluster bootstrap intervals from 1,000 seeded draws. Paired differences use the same sampled sites. Unseen comparisons use rows unseen to both methods. An interval is unavailable if fewer than 950 draws define the metric or fewer than two sites are available.

| Method | Subset | Rows | Sites | Balanced accuracy | Precision | Recall |
|---|---|---:|---:|---|---|---|
| candidate | natural | 5681 | 255 | 85.30% [83.59, 87.09] | 91.90% [90.12, 93.56] | 93.92% [92.58, 95.05] |
| candidate | unseenNames | 130 | 56 | 55.04% [48.86, 61.54] | 63.64% [24.93, 90.91] | 14.89% [4.28, 26.39] |
| production-rules | natural | 5681 | 255 | 70.04% [67.27, 72.83] | 92.37% [89.80, 94.40] | 52.25% [47.45, 57.40] |
| production-rules | unseenNames | 5681 | 255 | 70.04% [67.27, 72.83] | 92.37% [89.80, 94.40] | 52.25% [47.45, 57.40] |
| production-v1 | natural | 5681 | 255 | 64.44% [63.11, 65.71] | 83.91% [81.76, 86.12] | 62.82% [61.31, 64.28] |
| production-v1 | unseenNames | 5051 | 253 | 62.93% [61.56, 64.19] | 81.89% [79.06, 84.45] | 59.32% [57.18, 61.13] |
| study-N1-C2 | natural | 5681 | 255 | 81.28% [79.43, 83.14] | 89.62% [87.57, 91.69] | 92.87% [91.44, 94.08] |
| study-N1-C2 | unseenNames | 395 | 112 | 60.18% [53.90, 66.53] | 54.27% [43.40, 64.21] | 61.71% [52.22, 71.14] |

### Paired candidate differences

| Baseline | Subset | Rows | Balanced accuracy difference |
|---|---|---:|---|
| production-rules | natural | 5681 | 15.25% [12.94, 17.70] |
| production-rules | unseenNames | 130 | 4.08% [-5.82, 15.18] |
| production-v1 | natural | 5681 | 20.86% [19.07, 22.80] |
| production-v1 | unseenNames | 130 | -7.52% [-18.62, 0.88] |
| study-N1-C2 | natural | 5681 | 4.02% [2.66, 5.44] |
| study-N1-C2 | unseenNames | 130 | -4.69% [-18.18, 6.58] |

### Lookup and declaration disagreement

| Method | Lookup hits | Hit rate | Hit accuracy | Disagreements |
|---|---:|---|---|---:|
| candidate | 5531 | 97.36% | 90.04% | 551 |
| production-rules | 0 | 0.00% | N/A | 0 |
| production-v1 | 0 | 0.00% | N/A | 0 |
| study-N1-C2 | 5262 | 92.62% | 88.90% | 584 |

Normalized names with conflicting site labels: 128.

## 3. Crawl and privacy

| Status | Sites |
|---|---:|
| blocked | 1082 |
| consent-api-missing | 13 |
| declaration-failed | 5 |
| navigation-failed | 80 |
| no-matched-labeled-cookie | 22 |
| no-supported-cmp | 5409 |
| no-usable-declaration | 59 |
| redirect-outside-frame | 44 |
| robots-disallowed | 178 |
| robots-unavailable | 2226 |
| timeout | 2 |
| usable | 255 |

### Shard exclusions

Included sites: 9375; excluded reserved sites: 625 / 10000.

Publication requires at most 25% excluded sites. Health uses included shards only. Excluded payloads are removed before the deliverable audit and upload.

| Excluded shard | Reserved sites | Reason code |
|---|---:|---|
| 9 | 625 | privacy-rejected |


### Coverage and Health

| Measure | Count | Rate | Rule |
|---|---:|---:|---|
| Usable / visited | 255 / 6972 | 3.66% | At least 1.5% |
| Robots response/protocol failures / attempted | 271 / 9375 | 2.89% | At most 20% |
| Unreachable + TLS / attempted | 1958 / 9375 | 20.89% | Report only; no gate |

Visited means robots permitted an origin and document navigation started. The 20% cap counts only server-error, redirect-limit, too-large, and network-error, once per site. Unreachable plus tls-error is the study navigation-failed equivalent and has no gate. Counts use the final robots outcome after any HTTP fallback.

| CMP family | Attempted sites |
|---|---:|
| Cookiebot | 159 |
| OneTrust | 233 |
| None | 8983 |

| Robots status | Sites |
|---|---:|
| absent-4xx | 1324 |
| allowed | 5644 |
| disallowed | 178 |
| network-error | 147 |
| not-checked | 0 |
| redirect-limit | 16 |
| server-error | 68 |
| tls-error | 190 |
| too-large | 40 |
| unreachable | 1768 |

Visited but not recorded: 0. These count as attempted; their document/robots outcomes are unknown and they are never revisited.

Monthly releases are not directly comparable with the November 2026 study crawl: this crawler identifies itself as CookieGuardResearch/1.0, while the study used a Chrome user agent. Hosted Actions runs also originate from datacenter addresses. Consent managers may treat these requests differently; the hosted pilot measures their effect on yield.


No site is revisited. A site with an unverifiable robots policy is skipped conservatively. All shards run at concurrency 4 with a 30-second site cap. Cookies remain in memory; no browser traces, screenshots, storage-state files, page text, or raw exceptions are exported.

Privacy receipts record the frozen crawler's incremental cross-scan: strings of at least 8 characters, with independently observed cookie names, domains, and numeric coincidences accounted for. Short strings are protected by fixed schemas and exclusion of contents fields. Grep is an additional check, not proof that arbitrary unknown secrets are impossible.

## 4. Training and provenance

Training rows: 362096; normalized names: 12513; threshold: 0.61. No current-period refresh rows enter training or lookup construction.

C2: 150 trees, depth 12, minimum split 5, minimum leaf 2, balanced weights, random state 42. Threshold selection holds out normalized names using the release-period seed, then refits on historical rows only.

The v1 unseen-name membership conservatively includes all names in the supplied production training source (including validation); its exact historical fit membership was not recorded. Website declarations are proxy labels, and Cookiebot/OneTrust coverage is not representative of all websites.

Model SHA-256: b3435f5293bfee20d487c5865848f9955c3f954c0fd4485dd344a4657fcdb96b

Lookup SHA-256: 630881e732925a887a4ae2609ce65c553ff9aa8e97815ceec7b84589496c752b

Dataset SHA-256: 0eb808fef8bbf98c1b8df0da3733636d4b963300e34a1baf35f538ec5b244bbc

## 5. Validation evidence

npm test: 107 tests; passed=True. Both real Browser Use scenarios invoke the candidate model. The test adapter is isolated from the shipped bridge.

The included crawl data uses 15 shards. A separate browser fixture exercises a usable Cookiebot declaration, consent, reload, 38-feature extraction, and content exclusion without any public requests. Fixture results are not added to the dataset or its yield.

See privacy-audit.json for the SHA-256 output inventory and grep-proof.txt for actual zero-match checks. The privacy audit is run after this report is written.

## 6. Decision

No model PR is eligible.
Package defaults are unchanged. No package publication is performed.
