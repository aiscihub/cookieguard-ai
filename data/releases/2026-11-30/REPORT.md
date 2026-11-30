# Dataset refresh report: 2026-11-30

**Candidate artifacts only. Every model release requires human approval.**

Tranco list: 648JX. Attempted sites: 7500; visited sites: 5485; usable sites: 234; labeled cookies: 5717.

## 1. Gates

| Gate | Result | Evidence |
|---|---|---|
| No regression | PASS | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": 0.09135879336506854, "production-v1": 0.1796365068047116}} |
| Unseen names | FAIL | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": -0.03487438996783421, "production-v1": -0.03782076093511153}} |
| Canaries | PASS | npm test with candidate preload; real Browser Use candidate bridge: FAIL CG001 / PASS |
| Parity | PASS | ONNX versus scikit-learn <= 1e-5 on 1000 rows; {"maxAbsoluteDifference": 4.972656159792088e-07} |
| Privacy | PASS | every included shard passed its own cross-scan and structural check |
| Coverage | PASS | excluded reserved sites / frame <= 25%; at least one included shard; {"evidenceValid": true, "excludedRate": 0.25, "excludedSites": 2500, "includedSites": 7500, "plannedSites": 10000} |
| Health | PASS | usable / visited >= 1.5%; robots response/protocol failures / attempted <= 20%; {"attemptedSites": 7500, "robotsAvailabilityPassed": true, "robotsUnavailableDefinition": "robotsStatus server-error, redirect-limit, too-large, or network-error; each site counted once", "robotsUnavailableRate": 0.034666666666666665, "robotsUnavailableSites": 260, "unreachableOrTlsDefinition": "unreachable plus tls-error; study navigation-failed equivalent; reported only, no gate", "unreachableOrTlsRate": 0.21693333333333334, "unreachableOrTlsSites": 1627, "usableSiteYield": 0.04266180492251595, "usableSites": 234, "visitedSites": 5485, "yieldPassed": true} |

## 2. Evaluation

Tracker is the positive class. Intervals are 95% site-cluster bootstrap intervals from 1,000 seeded draws. Paired differences use the same sampled sites. Unseen comparisons use rows unseen to both methods. An interval is unavailable if fewer than 950 draws define the metric or fewer than two sites are available.

| Method | Subset | Rows | Sites | Balanced accuracy | Precision | Recall |
|---|---|---:|---:|---|---|---|
| candidate | natural | 5717 | 234 | 83.75% [81.86, 85.70] | 91.43% [89.29, 93.23] | 93.52% [92.25, 94.70] |
| candidate | unseenNames | 213 | 75 | 60.36% [52.25, 68.29] | 47.06% [32.50, 61.06] | 53.33% [37.14, 69.33] |
| production-rules | natural | 5717 | 234 | 71.80% [68.50, 74.71] | 93.33% [91.09, 95.21] | 55.33% [49.13, 60.95] |
| production-rules | unseenNames | 5717 | 234 | 71.80% [68.50, 74.71] | 93.33% [91.09, 95.21] | 55.33% [49.13, 60.95] |
| production-v1 | natural | 5717 | 234 | 63.48% [61.95, 64.98] | 83.83% [81.20, 86.24] | 63.05% [61.47, 64.58] |
| production-v1 | unseenNames | 5165 | 232 | 62.45% [60.78, 64.01] | 82.60% [79.14, 85.62] | 60.01% [58.13, 61.68] |
| study-N1-C2 | natural | 5717 | 234 | 81.02% [79.01, 82.95] | 89.95% [87.48, 91.96] | 92.77% [91.44, 93.94] |
| study-N1-C2 | unseenNames | 429 | 109 | 62.34% [56.39, 68.05] | 55.84% [43.33, 66.67] | 67.54% [58.20, 75.64] |

### Paired candidate differences

| Baseline | Subset | Rows | Balanced accuracy difference |
|---|---|---:|---|
| production-rules | natural | 5717 | 11.95% [9.14, 15.16] |
| production-rules | unseenNames | 213 | 5.14% [-3.49, 13.62] |
| production-v1 | natural | 5717 | 20.27% [17.96, 22.63] |
| production-v1 | unseenNames | 213 | 7.22% [-3.78, 16.94] |
| study-N1-C2 | natural | 5717 | 2.73% [1.69, 3.75] |
| study-N1-C2 | unseenNames | 213 | 3.97% [-0.99, 8.24] |

### Lookup and declaration disagreement

| Method | Lookup hits | Hit rate | Hit accuracy | Disagreements |
|---|---:|---|---|---:|
| candidate | 5491 | 96.05% | 89.71% | 565 |
| production-rules | 0 | 0.00% | N/A | 0 |
| production-v1 | 0 | 0.00% | N/A | 0 |
| study-N1-C2 | 5269 | 92.16% | 88.95% | 582 |

Normalized names with conflicting site labels: 126.

## 3. Crawl and privacy

| Status | Sites |
|---|---:|
| blocked | 800 |
| consent-api-missing | 1 |
| declaration-failed | 9 |
| navigation-failed | 54 |
| no-matched-labeled-cookie | 16 |
| no-supported-cmp | 4277 |
| no-usable-declaration | 50 |
| redirect-outside-frame | 37 |
| reload-failed | 2 |
| robots-disallowed | 134 |
| robots-unavailable | 1885 |
| timeout | 1 |
| usable | 234 |

### Shard exclusions

Included sites: 7500; excluded reserved sites: 2500 / 10000.

Publication requires at most 25% excluded sites. Health uses included shards only. Excluded payloads are removed before the deliverable audit and upload.

| Excluded shard | Reserved sites | Reason code |
|---|---:|---|
| 2 | 625 | privacy-rejected |
| 7 | 625 | privacy-rejected |
| 10 | 625 | privacy-rejected |
| 16 | 625 | privacy-rejected |


### Coverage and Health

| Measure | Count | Rate | Rule |
|---|---:|---:|---|
| Usable / visited | 234 / 5485 | 4.27% | At least 1.5% |
| Robots response/protocol failures / attempted | 260 / 7500 | 3.47% | At most 20% |
| Unreachable + TLS / attempted | 1627 / 7500 | 21.69% | Report only; no gate |

Visited means robots permitted an origin and document navigation started. The 20% cap counts only server-error, redirect-limit, too-large, and network-error, once per site. Unreachable plus tls-error is the study navigation-failed equivalent and has no gate. Counts use the final robots outcome after any HTTP fallback.

| CMP family | Attempted sites |
|---|---:|
| Cookiebot | 104 |
| OneTrust | 239 |
| None | 7157 |

| Robots status | Sites |
|---|---:|
| absent-4xx | 1028 |
| allowed | 4451 |
| disallowed | 134 |
| network-error | 155 |
| not-checked | 0 |
| redirect-limit | 12 |
| server-error | 48 |
| tls-error | 166 |
| too-large | 45 |
| unreachable | 1461 |

Visited but not recorded: 0. These count as attempted; their document/robots outcomes are unknown and they are never revisited.

Monthly releases are not directly comparable with the November 2026 study crawl: this crawler identifies itself as CookieGuardResearch/1.0, while the study used a Chrome user agent. Hosted Actions runs also originate from datacenter addresses. Consent managers may treat these requests differently; the hosted pilot measures their effect on yield.


No site is revisited. A site with an unverifiable robots policy is skipped conservatively. All shards run at concurrency 4 with a 30-second site cap. Cookies remain in memory; no browser traces, screenshots, storage-state files, page text, or raw exceptions are exported.

Privacy receipts record the frozen crawler's incremental cross-scan: strings of at least 8 characters, with independently observed cookie names, domains, and numeric coincidences accounted for. Short strings are protected by fixed schemas and exclusion of contents fields. Grep is an additional check, not proof that arbitrary unknown secrets are impossible.

## 4. Training and provenance

Training rows: 326868; normalized names: 11264; threshold: 0.44. No current-period refresh rows enter training or lookup construction.

C2: 150 trees, depth 12, minimum split 5, minimum leaf 2, balanced weights, random state 42. Threshold selection holds out normalized names using the release-period seed, then refits on historical rows only.

The v1 unseen-name membership conservatively includes all names in the supplied production training source (including validation); its exact historical fit membership was not recorded. Website declarations are proxy labels, and Cookiebot/OneTrust coverage is not representative of all websites.

Model SHA-256: 41d939eaf88c090946b70e3850543caea246f0419a85d7dd11a77f9f88ef344c

Lookup SHA-256: 044faa4a1a7d17e76c0321522ccfea34b012ad87ace413f8a6bc200cac254951

Dataset SHA-256: 38336fb38bc2cfa05cbf8be82b96bf573f39bf4f2107e4141f56b3672dd6c629

## 5. Validation evidence

npm test: 133 tests; passed=True. Both real Browser Use scenarios invoke the candidate model. The test adapter is isolated from the shipped bridge.

The included crawl data uses 12 shards. A separate browser fixture exercises a usable Cookiebot declaration, consent, reload, 38-feature extraction, and content exclusion without any public requests. Fixture results are not added to the dataset or its yield.

See privacy-audit.json for the SHA-256 output inventory and grep-proof.txt for actual zero-match checks. The privacy audit is run after this report is written.

## 6. Decision

No model PR is eligible.
Package defaults are unchanged. No package publication is performed.
