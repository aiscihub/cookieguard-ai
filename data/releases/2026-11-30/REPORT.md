# Dataset refresh report: 2026-11-30

**Candidate artifacts only. Every model release requires human approval.**

Tranco list: 648JX. Attempted sites: 9375; visited sites: 6239; usable sites: 257; labeled cookies: 6133.

## 1. Gates

| Gate | Result | Evidence |
|---|---|---|
| No regression | PASS | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": 0.0971760383493569, "production-v1": 0.18000994826943967}} |
| Unseen names | FAIL | paired balanced-accuracy lower 95% bound >= -0.01 against both production baselines; {"lowerBounds": {"production-rules": -0.007981815977320538, "production-v1": -0.01229310258087235}} |
| Canaries | PASS | npm test with candidate preload; real Browser Use candidate bridge: FAIL CG001 / PASS |
| Parity | PASS | ONNX versus scikit-learn <= 1e-5 on 1000 rows; {"maxAbsoluteDifference": 4.972656159792088e-07} |
| Privacy | PASS | every included shard passed its own cross-scan and structural check |
| Coverage | PASS | excluded reserved sites / frame <= 25%; at least one included shard; {"evidenceValid": true, "excludedRate": 0.0625, "excludedSites": 625, "includedSites": 9375, "plannedSites": 10000} |
| Health | PASS | usable / visited >= 1.5%; robots response/protocol failures / attempted <= 20%; {"attemptedSites": 9375, "robotsAvailabilityPassed": true, "robotsUnavailableDefinition": "robotsStatus server-error, redirect-limit, too-large, or network-error; each site counted once", "robotsUnavailableRate": 0.030826666666666665, "robotsUnavailableSites": 289, "unreachableOrTlsDefinition": "unreachable plus tls-error; study navigation-failed equivalent; reported only, no gate", "unreachableOrTlsRate": 0.19232, "unreachableOrTlsSites": 1803, "usableSiteYield": 0.041192498797884274, "usableSites": 257, "visitedSites": 6239, "yieldPassed": true} |

## 2. Evaluation

Tracker is the positive class. Intervals are 95% site-cluster bootstrap intervals from 1,000 seeded draws. Paired differences use the same sampled sites. Unseen comparisons use rows unseen to both methods. An interval is unavailable if fewer than 950 draws define the metric or fewer than two sites are available.

| Method | Subset | Rows | Sites | Balanced accuracy | Precision | Recall |
|---|---|---:|---:|---|---|---|
| candidate | natural | 6133 | 257 | 84.02% [82.17, 85.76] | 91.61% [89.66, 93.22] | 93.35% [92.06, 94.47] |
| candidate | unseenNames | 234 | 86 | 61.88% [54.85, 69.22] | 49.45% [35.44, 63.44] | 54.22% [38.71, 68.36] |
| production-rules | natural | 6133 | 257 | 71.69% [68.81, 74.42] | 93.25% [91.05, 94.97] | 55.19% [49.63, 60.16] |
| production-rules | unseenNames | 6133 | 257 | 71.69% [68.81, 74.42] | 93.25% [91.05, 94.97] | 55.19% [49.63, 60.16] |
| production-v1 | natural | 6133 | 257 | 63.69% [62.22, 65.19] | 83.90% [81.33, 86.21] | 63.33% [61.91, 64.72] |
| production-v1 | unseenNames | 5539 | 255 | 62.63% [61.07, 64.07] | 82.66% [79.43, 85.29] | 60.24% [58.41, 61.78] |
| study-N1-C2 | natural | 6133 | 257 | 81.38% [79.35, 83.33] | 90.16% [87.92, 91.99] | 92.71% [91.46, 93.83] |
| study-N1-C2 | unseenNames | 457 | 120 | 62.93% [57.49, 68.93] | 55.97% [43.80, 66.93] | 67.66% [58.89, 75.68] |

### Paired candidate differences

| Baseline | Subset | Rows | Balanced accuracy difference |
|---|---|---:|---|
| production-rules | natural | 6133 | 12.33% [9.72, 15.27] |
| production-rules | unseenNames | 234 | 7.18% [-0.80, 15.47] |
| production-v1 | natural | 6133 | 20.33% [18.00, 22.47] |
| production-v1 | unseenNames | 234 | 8.10% [-1.23, 17.14] |
| study-N1-C2 | natural | 6133 | 2.64% [1.65, 3.64] |
| study-N1-C2 | unseenNames | 234 | 4.00% [-0.29, 7.83] |

### Lookup and declaration disagreement

| Method | Lookup hits | Hit rate | Hit accuracy | Disagreements |
|---|---:|---|---|---:|
| candidate | 5884 | 95.94% | 89.70% | 606 |
| production-rules | 0 | 0.00% | N/A | 0 |
| production-v1 | 0 | 0.00% | N/A | 0 |
| study-N1-C2 | 5656 | 92.22% | 89.04% | 620 |

Normalized names with conflicting site labels: 135.

## 3. Crawl and privacy

| Status | Sites |
|---|---:|
| blocked | 921 |
| consent-api-missing | 1 |
| declaration-failed | 10 |
| navigation-failed | 58 |
| no-matched-labeled-cookie | 19 |
| no-supported-cmp | 4862 |
| no-usable-declaration | 59 |
| redirect-outside-frame | 45 |
| reload-failed | 2 |
| robots-disallowed | 154 |
| robots-unavailable | 2090 |
| timeout | 1 |
| usable | 257 |
| visited-not-recorded | 896 |

### Resume plan: 46411683892

Resume crawls only remainingSiteIds; recorded and visitedNotRecorded sites are never revisited.

Recorded: 7500; visited but not recorded: 1172; never visited: 1328. Kept usable sites: 234; kept cookie rows: 5717.

Explicit visited-prefix inputs: none.

| Shard | State | Recorded | Visited, not recorded | Remaining | Kept rows |
|---|---|---:|---:|---:|---:|
| 1 | complete | 625 | 0 | 0 | 688 |
| 2 | failed-closed | 0 | 52 | 573 | 0 |
| 3 | complete | 625 | 0 | 0 | 335 |
| 4 | complete | 625 | 0 | 0 | 409 |
| 5 | complete | 625 | 0 | 0 | 648 |
| 6 | complete | 625 | 0 | 0 | 628 |
| 7 | failed-closed | 0 | 380 | 245 | 0 |
| 8 | complete | 625 | 0 | 0 | 404 |
| 9 | complete | 625 | 0 | 0 | 411 |
| 10 | failed-closed | 0 | 464 | 161 | 0 |
| 11 | complete | 625 | 0 | 0 | 387 |
| 12 | complete | 625 | 0 | 0 | 383 |
| 13 | complete | 625 | 0 | 0 | 641 |
| 14 | complete | 625 | 0 | 0 | 348 |
| 15 | complete | 625 | 0 | 0 | 435 |
| 16 | failed-closed | 0 | 276 | 349 | 0 |

Recorded prefixes are preserved by digest. Their original batch scans are source evidence; old cookie contents are unavailable for a new scan. New visits retain a separate privacy receipt. Visited-not-recorded attempts have unknown document/robots outcomes and no cookie rows.


### Shard exclusions

Included sites: 9375; excluded reserved sites: 625 / 10000.

Publication requires at most 25% excluded sites. Health uses included shards only. Excluded payloads are removed before the deliverable audit and upload.

| Excluded shard | Reserved sites | Reason code |
|---|---:|---|
| 16 | 625 | privacy-rejected |


### Coverage and Health

| Measure | Count | Rate | Rule |
|---|---:|---:|---|
| Usable / visited | 257 / 6239 | 4.12% | At least 1.5% |
| Robots response/protocol failures / attempted | 289 / 9375 | 3.08% | At most 20% |
| Unreachable + TLS / attempted | 1803 / 9375 | 19.23% | Report only; no gate |

Visited means robots permitted an origin and document navigation started. The 20% cap counts only server-error, redirect-limit, too-large, and network-error, once per site. Unreachable plus tls-error is the study navigation-failed equivalent and has no gate. Counts use the final robots outcome after any HTTP fallback.

| CMP family | Attempted sites |
|---|---:|
| Cookiebot | 118 |
| OneTrust | 268 |
| None | 8989 |

| Robots status | Sites |
|---|---:|
| absent-4xx | 1188 |
| allowed | 5045 |
| disallowed | 154 |
| network-error | 166 |
| not-checked | 896 |
| redirect-limit | 14 |
| server-error | 56 |
| tls-error | 182 |
| too-large | 53 |
| unreachable | 1621 |

Visited but not recorded: 896. These count as attempted; their document/robots outcomes are unknown and they are never revisited.

Monthly releases are not directly comparable with the November 2026 study crawl: this crawler identifies itself as CookieGuardResearch/1.0, while the study used a Chrome user agent. Hosted Actions runs also originate from datacenter addresses. Consent managers may treat these requests differently; the hosted pilot measures their effect on yield.


No site is revisited. A site with an unverifiable robots policy is skipped conservatively. All shards run at concurrency 4 with a 30-second site cap. Cookies remain in memory; no browser traces, screenshots, storage-state files, page text, or raw exceptions are exported.

Privacy receipts record the frozen crawler's incremental cross-scan: strings of at least 8 characters, with independently observed cookie names, domains, and numeric coincidences accounted for. Short strings are protected by fixed schemas and exclusion of contents fields. Grep is an additional check, not proof that arbitrary unknown secrets are impossible.

## 4. Training and provenance

Training rows: 326868; normalized names: 11264; threshold: 0.44. No current-period refresh rows enter training or lookup construction.

C2: 150 trees, depth 12, minimum split 5, minimum leaf 2, balanced weights, random state 42. Threshold selection holds out normalized names using the release-period seed, then refits on historical rows only.

The v1 unseen-name membership conservatively includes all names in the supplied production training source (including validation); its exact historical fit membership was not recorded. Website declarations are proxy labels, and Cookiebot/OneTrust coverage is not representative of all websites.

Model SHA-256: 7c1f4b8e4db4914ff7e97a4359d4c18311a97ae49bd9e52d12fec0abff3e6dce

Lookup SHA-256: 044faa4a1a7d17e76c0321522ccfea34b012ad87ace413f8a6bc200cac254951

Dataset SHA-256: 0e6910082189115a43d6ce5af1d90881edd83410d59090b95fb8fddc22ae17a8

## 5. Validation evidence

npm test: 133 tests; passed=True. Both real Browser Use scenarios invoke the candidate model. The test adapter is isolated from the shipped bridge.

The included crawl data uses 15 shards. A separate browser fixture exercises a usable Cookiebot declaration, consent, reload, 38-feature extraction, and content exclusion without any public requests. Fixture results are not added to the dataset or its yield.

See privacy-audit.json for the SHA-256 output inventory and grep-proof.txt for actual zero-match checks. The privacy audit is run after this report is written.

## 6. Decision

No model PR is eligible.
Package defaults are unchanged. No package publication is performed.
