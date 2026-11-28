# CookieGuard cumulative cookie names

**Version through 2026-11-23** · 3 sources · 29,988 cookies · 1,345 websites · 3,600 cookie names · CC BY 4.0

Every cookie name that websites have been seen setting in CookieGuard's crawls since November 2026, with what those websites declared each cookie to be for. One entry per name answers: how many websites set it, how many of them called it a tracker, when it was first and last seen, and how it is usually configured (`Secure`, `HttpOnly`, `SameSite`, lifetime). Search it at https://aiscihub.github.io/cookieguard-ai/database.html.

The dataset grows with every weekly crawl. Each crawl visits websites that no earlier crawl visited, so a new version adds websites and, usually, a few hundred names not seen before. No cookie value is in any file.

**How it differs from the other CookieGuard files**

| File | What it is | Changes |
|---|---|---|
| this dataset | All 2026 observations, aggregated per cookie name | every weekly crawl |
| `../known-cookie-names.json` | The lookup table CookieGuard checks before its model (2021 crawl, 2026 tuning crawl, Open Cookie Database) | only through a reviewed model release |
| `../cookies-2026.jsonl`, `../releases/<date>/cookies.jsonl` | One row per observed cookie, for one crawl | never; each crawl is a new folder |

1,881 of the 3,600 names here are not in the lookup table, so CookieGuard would classify them with its model. Of all names, 1,799 are declared mostly as trackers, 1,733 mostly as not trackers, and 68 have equal votes.

## Files

| File | Contents | URL |
|---|---|---|
| `cookie-names.json` | Header plus one entry per name; the full dataset | https://aiscihub.github.io/cookieguard-ai/data/cumulative/cookie-names.json |
| `cookie-names.csv` | The entries, one row per name, for spreadsheets | https://aiscihub.github.io/cookieguard-ai/data/cumulative/cookie-names.csv |
| `summary.json` | The header only: version, sources and totals | https://aiscihub.github.io/cookieguard-ai/data/cumulative/summary.json |
| `schema.json` | JSON Schema (draft 2020-12) for both JSON files | https://aiscihub.github.io/cookieguard-ai/data/cumulative/schema.json |
| `README.md` | This description, regenerated with the data | |

These URLs always serve the latest version. To pin a version, use the repository copy at a fixed commit: `https://raw.githubusercontent.com/aiscihub/cookieguard-ai/<commit>/data/cumulative/cookie-names.json`, and record the file's `version` field.

## Sources

A source is the November 2026 study or one published crawl release.

| Source | Kind | Published | Cookies | Websites | Names | New names | Not in lookup |
|---|---|---|---:|---:|---:|---:|---:|
| November 2026 study (`2026-11-study`) | study | 2026-11-13 | 16,571 | 788 | 2,781 | 2,781 | 1,330 |
| `2026-11` | monthly | 2026-11-14 | 7,542 | 309 | 1,157 | 455 | 388 |
| `2026-11-23` | weekly | 2026-11-27 | 5,875 | 248 | 1,116 | 364 | 364 |

## Schema

`cookie-names.json` is one object. `summary.json` is the same object without `names`. `schema.json` defines both, and a test checks every entry against it.

### Header

| Field | Type | Meaning |
|---|---|---|
| `schemaVersion` | integer | `1`. Raised only for changes that break readers |
| `title` | string | `CookieGuard cumulative cookie names` |
| `version` | string | `through <id>`, the newest source included |
| `generated` | string | Publication time (ISO 8601, UTC) of the newest source |
| `license` | string | `CC-BY-4.0` |
| `note` | string | Short statement of provenance and limits |
| `normalization` | string | The rule that turns a cookie name into `name` (below) |
| `sources` | array | One object per source, oldest first: `id`, `kind` (`study`, `monthly`, `weekly`), `title`, `createdAt`, `rows`, `sites`, `names`, `newNames` (names no earlier source had), `rowsWithNewNames`, `namesNotInLookup`, `rawNamesWithheld`, and `cumulative` (`rows`, `sites`, `names` up to this source) |
| `counts` | object | Totals: `sources`, `rows`, `sites`, `names`, `namesNotInLookup`, `rawNamesWithheld`, and `labels` (names per `label`) |
| `names` | array | The entries, sorted by `name` (`cookie-names.json` only) |

### Entry

| Field | Type | Meaning |
|---|---|---|
| `name` | string | Normalized cookie name, the key of the entry |
| `label` | `tracker` · `not-tracker` · `tie` | Majority of the two vote counts |
| `trackerVotes` | integer | Observed cookies whose website declared them Analytics, Statistics or Advertising |
| `notTrackerVotes` | integer | Observed cookies whose website declared them Necessary, Functional or Preference |
| `observations` | integer | Observed cookies with this name; equals the two vote counts added |
| `sites` | integer | Websites that set it. Can be below `observations` when one website sets several cookies with the same normalized name |
| `perSource` | object | Observed cookies per source `id`; only sources that saw the name |
| `firstSeen`, `lastSeen` | string | First and last source `id` that saw it |
| `inLookup` | boolean | Whether CookieGuard's lookup table matches at least one spelling, in the order CookieGuard uses: exact name, normalized name, Open Cookie Database exact, then prefix |
| `secure`, `httpOnly`, `session` | integer | Observed cookies with the `Secure` flag, the `HttpOnly` flag, or no expiry |
| `sameSite` | object | Observed cookies per `SameSite` value (`None`, `Lax`, `Strict`) |
| `medianLifetimeSeconds` | integer or null | Median lifetime of the persistent cookies; null when all were session cookies |
| `categories` | object | Observed cookies per category the websites declared (`advertising`, `analytics`, `statistics`, `necessary`, `functional`, `preference`) |
| `rawNames` | array of [string, integer] | Up to five most common exact spellings, with counts |
| `rawNameCount` | integer | Distinct exact spellings listed in the data |
| `rawNamesWithheld` | integer, optional | Present when some spellings look like a credential (for example a PostHog cookie carrying its project key). They are counted everywhere but never listed |
| `domains` | array of [string, integer] | Up to three most common cookie domains, with counts |

Normalization: lowercase; split on _ . -; a piece with 6+ chars mixing letters and digits, or 8+ hex chars, becomes #; every digit run becomes 0. So `_ga_ABC123XYZ` becomes `_ga_#`, and `ConsolidatedConsent` becomes `consolidatedconsent`.

### Example entry

```json
{
  "categories": {"advertising": 328, "analytics": 12, "functional": 163, "necessary": 348},
  "domains": [["linkedin.com", 138], ["twitter.com", 68], ["t.co", 58]],
  "firstSeen": "2026-11-study",
  "httpOnly": 851,
  "inLookup": true,
  "label": "not-tracker",
  "lastSeen": "2026-11-23",
  "medianLifetimeSeconds": 1795,
  "name": "__cf_bm",
  "notTrackerVotes": 511,
  "observations": 851,
  "perSource": {"2026-11": 274, "2026-11-23": 229, "2026-11-study": 348},
  "rawNameCount": 1,
  "rawNames": [["__cf_bm", 851]],
  "sameSite": {"Lax": 5, "None": 846},
  "secure": 846,
  "session": 0,
  "sites": 368,
  "trackerVotes": 340
}
```

### CSV columns

The CSV has one row per entry. Columns that differ from the JSON: `normalizedName` is `name`; `sources` is the number of sources that saw it; `sameSiteNone`, `sameSiteLax` and `sameSiteStrict` split `sameSite`; `categories` is `category:count` pairs joined by `;`; `rawNames` and `domains` are the values joined by `;`, without counts; `medianLifetimeSeconds` is empty for session-only names. A cell that starts with `=`, `+`, `-` or `@` gets a leading apostrophe so spreadsheets do not run it as a formula. Use the JSON when exact names matter.

## Use it

Look a cookie up by normalizing its name first. Python, standard library only:

```python
import json, re, urllib.request

URL = "https://aiscihub.github.io/cookieguard-ai/data/cumulative/cookie-names.json"
data = json.load(urllib.request.urlopen(URL))
names = {entry["name"]: entry for entry in data["names"]}

def normalize(name):
    pieces = re.split(r"([_.-])", name.strip().lower())
    out = []
    for piece in pieces:
        mixed = len(piece) >= 6 and re.search("[a-z]", piece) and re.search("[0-9]", piece)
        hexy = len(piece) >= 8 and re.fullmatch("[0-9a-f]+", piece) and re.search("[a-f]", piece)
        out.append("#" if mixed or hexy else piece)
    return re.sub(r"\d+", "0", "".join(out))

entry = names.get(normalize("_ga_ABC123XYZ"))  # the "_ga_#" entry
if entry:
    share = entry["trackerVotes"] / entry["observations"]
    print(entry["label"], f"{share:.0%} declared tracker on {entry['sites']} websites")
```

pandas, for analysis:

```python
import pandas as pd

df = pd.read_csv("https://aiscihub.github.io/cookieguard-ai/data/cumulative/cookie-names.csv",
                 keep_default_na=False, na_values={"medianLifetimeSeconds": [""]})
df["trackerShare"] = df.trackerVotes / df.observations
# Names declared as trackers by at least 90% of at least 10 websites
common = df[(df.sites >= 10) & (df.trackerShare >= 0.9)].sort_values("sites", ascending=False)
```

`keep_default_na=False` keeps cookies literally named `null` or `NA` as text.

JavaScript, in a browser or Node 18+:

```js
const data = await (await fetch("https://aiscihub.github.io/cookieguard-ai/data/cumulative/cookie-names.json")).json();
const byName = new Map(data.names.map(entry => [entry.name, entry]));
const normalize = name => name.trim().toLowerCase().split(/([_.-])/).map(piece =>
  /^[_.-]$/.test(piece) ? piece
    : (piece.length >= 6 && /[a-z]/.test(piece) && /[0-9]/.test(piece)) ||
      (piece.length >= 8 && /^[0-9a-f]+$/.test(piece) && /[a-f]/.test(piece)) ? "#" : piece
).join("").replace(/\d+/g, "0");
console.log(byName.get(normalize("__cf_bm")));
```

Command line, with `curl` and `jq`:

```sh
curl -s https://aiscihub.github.io/cookieguard-ai/data/cumulative/cookie-names.json -o cookie-names.json
# One name
jq '.names[] | select(.name == "__cf_bm") | {label, trackerVotes, notTrackerVotes, sites}' cookie-names.json
# Names first seen in the newest source
jq -r '.sources[-1].id as $newest | .names[] | select(.firstSeen == $newest) | .name' cookie-names.json
```

## Reading the votes

- A vote is one cookie on one website, labeled by that website's own consent banner. Websites disagree: `__cf_bm` is declared both ways. Use the two vote counts, not only `label`.
- Weigh evidence by `sites`. A name seen on one or two websites says little; a threshold such as at least five websites and at least 80% agreement is a reasonable start.
- `label` can differ from the lookup table, which also counts a 2021 crawl. Both are kept on purpose: this dataset shows current declarations, the lookup shows what CookieGuard uses.
- To compare sources, use `perSource` together with the per-source files in `../releases/` (see Limits).

## How it is maintained

Each weekly crawl samples websites from the Tranco top 100,000 that no earlier crawl visited. After a crawl passes its privacy and health gates, `refresh/cumulative.py` rebuilds this folder from the November 2026 study and every published release in `../releases/index.json`, and the weekly data pull request publishes it with the new release. The privacy audit scans every file here. The same inputs always give the same files, and `refresh/tests/test_cumulative.py` fails if this folder does not match the published releases or the schema. Earlier versions are in the repository history (https://github.com/aiscihub/cookieguard-ai/commits/main/data/cumulative).

## Limits

- Labels are website declarations, not measured tracking behavior.
- Only websites running Cookiebot or OneTrust with a usable declaration are represented, about 3 to 5% of the websites each crawl attempts.
- Each crawl visits a website once, after accepting all cookies, from one location. Cookies set only after login or other interaction are absent.
- The study used a Chrome user agent. The weekly crawls identify themselves as CookieGuardResearch/1.0 and run from datacenter addresses, which some consent managers may treat differently.
- This dataset does not change CookieGuard's lookup or model. Those update only through a reviewed model release.

## License and citation

CC BY 4.0. Cite as:

> CookieGuard AI contributors, CookieGuard cumulative cookie names, through 2026-11-23, https://aiscihub.github.io/cookieguard-ai/database.html

Name the version you used. Site ranks come from the Tranco list (Le Pochat et al., NDSS 2019); each release names its list ID. Questions and corrections: https://github.com/aiscihub/cookieguard-ai/issues.
