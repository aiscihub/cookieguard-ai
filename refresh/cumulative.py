"""Build the cumulative cookie-name view from every published 2026 observation.

Sources are the frozen November 2026 study rows and every non-dry-run refresh release listed in
data/releases/index.json. Each refresh samples sites that no earlier crawl visited, so rows from
different sources never describe the same site and are combined without de-duplication.

The view answers "what has CookieGuard seen for this cookie name?" for people who query the
database. It never feeds CookieGuard's lookup or training: those change only through a reviewed
model release. Inputs and outputs are value-free; the same inputs always give the same bytes.

This is a released dataset, maintained with every weekly crawl. Outputs in data/cumulative/:
  cookie-names.json   one entry per normalized name, with votes, sites and attributes per source
  cookie-names.csv    the same entries, flattened
  summary.json        per-source and cumulative counts, oldest source first
  README.md           the dataset card: version, crawls, schema, limits, license and citation
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import csv
import io
import json
from pathlib import Path
import re
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CREDENTIAL, ROOT, load, rows, structural  # noqa: E402

SCHEMA_VERSION = 1
SAFE_PATH = re.compile(r"data/[A-Za-z0-9_./-]+")
TITLE = "CookieGuard cumulative cookie names"
NORMALIZATION = ("lowercase; split on _ . -; a piece with 6+ chars mixing letters and digits, "
                 "or 8+ hex chars, becomes #; every digit run becomes 0")
PAGE = "https://aiscihub.github.io/cookieguard-ai/database.html"
BASE = "https://aiscihub.github.io/cookieguard-ai/data/cumulative/"
REPO = "https://github.com/aiscihub/cookieguard-ai"
EXAMPLE_NAME = "__cf_bm"
TOP_RAW_NAMES, TOP_DOMAINS = 5, 3
CSV_FIELDS = ["normalizedName", "label", "trackerVotes", "notTrackerVotes", "observations", "sites",
              "sources", "firstSeen", "lastSeen", "inLookup", "secure", "httpOnly", "session",
              "sameSiteNone", "sameSiteLax", "sameSiteStrict", "medianLifetimeSeconds", "categories",
              "rawNames", "domains"]
NOTE = ("Website declarations from Cookiebot and OneTrust banners, combined across the November 2026 "
        "study and every published refresh. Each source visited different sites. The study used a "
        "Chrome user agent; refreshes identify themselves as CookieGuardResearch/1.0 and run from "
        "datacenter addresses, so per-source counts are kept. This view does not change CookieGuard's "
        "lookup, which updates only through a reviewed model release.")


def sources(root):
    """Published sources, oldest first. Dry runs never enter the cumulative view."""
    index = load(root / "data/releases/index.json")
    found = []
    for entry in index["releases"]:
        if entry.get("dryRun"):
            continue
        path = entry.get("jsonl") or entry["path"] + "cookies.jsonl"
        if not SAFE_PATH.fullmatch(path) or ".." in path:
            raise ValueError("unsafe-release-path")
        found.append({"id": entry["id"], "kind": entry["kind"], "title": entry["title"],
                      "createdAt": entry["createdAt"], "jsonl": path})
    ids = [s["id"] for s in found]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate-release-id")
    return sorted(found, key=lambda s: (s["createdAt"], s["id"]))


def lookup_index(root):
    """Mirror the database page: raw, normalized, then Open Cookie Database exact and prefix."""
    known = load(root / "data/known-cookie-names.json")
    raw = {e["name"] for e in known["cookieguard"]["raw"]}
    normalized = {e["name"] for e in known["cookieguard"]["normalized"]}
    ocd_exact = {e["name"] for e in known["ocd"] if e["match"] == "exact"}
    ocd_prefix = [e["name"] for e in known["ocd"] if e["match"] != "exact"]

    def hit(name, normalized_name):
        return (name in raw or normalized_name in normalized or name in ocd_exact
                or any(name.startswith(p) for p in ocd_prefix))
    return hit


class Entry:
    __slots__ = ("observations", "sites", "votes", "categories", "raw", "withheld", "domains", "secure",
                 "http_only", "session", "same_site", "lifetimes", "per_source", "in_lookup")

    def __init__(self):
        self.observations, self.sites, self.votes = 0, set(), Counter()
        self.categories, self.raw, self.domains = Counter(), Counter(), Counter()
        self.withheld = 0
        self.secure = self.http_only = self.session = 0
        self.same_site, self.lifetimes, self.per_source = Counter(), [], Counter()
        self.in_lookup = False

    def add(self, source_id, row, in_lookup):
        self.observations += 1
        self.sites.add((source_id, row["rank"]))
        self.votes[row["label"]] += 1
        self.categories[row["declaredCategory"]] += 1
        # A raw name that looks like a credential (for example a PostHog project key) is counted
        # but never listed; its normalized form replaces the key with #.
        if CREDENTIAL.search(str(row["name"])):
            self.withheld += 1
        else:
            self.raw[row["name"]] += 1
        self.domains[str(row["domain"]).lstrip(".")] += 1
        self.secure += bool(row["secure"])
        self.http_only += bool(row["httpOnly"])
        self.session += bool(row["session"])
        self.same_site[str(row["sameSite"])] += 1
        if not row["session"] and row.get("lifetimeSeconds") is not None:
            self.lifetimes.append(row["lifetimeSeconds"])
        self.per_source[source_id] += 1
        self.in_lookup = self.in_lookup or in_lookup


def top(counter, n):
    return [[k, v] for k, v in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]


def label(tracker, not_tracker):
    return "tracker" if tracker > not_tracker else "not-tracker" if not_tracker > tracker else "tie"


def build(root):
    order = sources(root)
    if not order:
        raise ValueError("no-published-sources")
    in_lookup = lookup_index(root)
    entries = defaultdict(Entry)
    seen_names, seen_sites, total_rows, summary = set(), 0, 0, []
    for source in order:
        source_rows = list(rows(root / source["jsonl"]))
        names, sites = set(), set()
        for row in source_rows:
            name = row["normalizedName"]
            if not structural({k: v for k, v in row.items() if k != "name"}):
                raise ValueError("structural-privacy-check-failed")
            hit = in_lookup(row["name"], name)
            entries[name].add(source["id"], row, hit)
            names.add(name)
            sites.add(row["rank"])
        new = names - seen_names
        not_in_lookup = {n for n in names if not entries[n].in_lookup}
        seen_names |= names
        seen_sites += len(sites)
        total_rows += len(source_rows)
        summary.append({**{k: source[k] for k in ("id", "kind", "title", "createdAt")},
                        "rows": len(source_rows), "sites": len(sites), "names": len(names),
                        "newNames": len(new),
                        "rowsWithNewNames": sum(r["normalizedName"] in new for r in source_rows),
                        "cumulative": {"rows": total_rows, "sites": seen_sites, "names": len(seen_names)}})
        summary[-1]["namesNotInLookup"] = len(not_in_lookup)
        summary[-1]["rawNamesWithheld"] = sum(bool(CREDENTIAL.search(str(r["name"]))) for r in source_rows)

    ids = [s["id"] for s in order]
    names = []
    for name in sorted(entries):
        e = entries[name]
        tracker, not_tracker = e.votes["tracker"], e.votes["not-tracker"]
        present = [i for i in ids if e.per_source[i]]
        names.append({
            "name": name, "label": label(tracker, not_tracker),
            "trackerVotes": tracker, "notTrackerVotes": not_tracker,
            "observations": e.observations, "sites": len(e.sites),
            "firstSeen": present[0], "lastSeen": present[-1],
            "perSource": {i: e.per_source[i] for i in present},
            "inLookup": e.in_lookup,
            "secure": e.secure, "httpOnly": e.http_only, "session": e.session,
            "sameSite": dict(sorted(e.same_site.items())),
            "medianLifetimeSeconds": round(statistics.median(e.lifetimes)) if e.lifetimes else None,
            "categories": dict(sorted(e.categories.items())),
            "rawNames": top(e.raw, TOP_RAW_NAMES), "rawNameCount": len(e.raw),
            "domains": top(e.domains, TOP_DOMAINS),
        })
        if e.withheld:
            names[-1]["rawNamesWithheld"] = e.withheld
    counts = {"sources": len(order), "rows": total_rows, "sites": seen_sites, "names": len(names),
              "rawNamesWithheld": sum(n.get("rawNamesWithheld", 0) for n in names),
              "namesNotInLookup": sum(not n["inLookup"] for n in names),
              "labels": dict(Counter(n["label"] for n in names))}
    generated = order[-1]["createdAt"]
    # summary.json is cookie-names.json without the names list; both share this header.
    head = {"schemaVersion": SCHEMA_VERSION, "title": TITLE, "version": "through " + ids[-1],
            "generated": generated, "license": "CC-BY-4.0", "note": NOTE,
            "normalization": NORMALIZATION, "sources": summary, "counts": counts}
    return {**head, "names": names}, head


def csv_text(view):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=CSV_FIELDS, lineterminator="\n")
    writer.writeheader()
    for n in view["names"]:
        cells = {
            "normalizedName": n["name"], "label": n["label"], "trackerVotes": n["trackerVotes"],
            "notTrackerVotes": n["notTrackerVotes"], "observations": n["observations"], "sites": n["sites"],
            "sources": len(n["perSource"]), "firstSeen": n["firstSeen"], "lastSeen": n["lastSeen"],
            "inLookup": n["inLookup"], "secure": n["secure"], "httpOnly": n["httpOnly"], "session": n["session"],
            "sameSiteNone": n["sameSite"].get("None", 0), "sameSiteLax": n["sameSite"].get("Lax", 0),
            "sameSiteStrict": n["sameSite"].get("Strict", 0),
            "medianLifetimeSeconds": "" if n["medianLifetimeSeconds"] is None else n["medianLifetimeSeconds"],
            "categories": ";".join(k + ":" + str(v) for k, v in n["categories"].items()),
            "rawNames": ";".join(k for k, _ in n["rawNames"]),
            "domains": ";".join(k for k, _ in n["domains"]),
        }
        # Escape spreadsheet formula prefixes, as the per-release CSV does; JSON keeps exact names.
        writer.writerow({k: ("'" + v if isinstance(v, str) and v.startswith(("=", "+", "-", "@")) else v)
                         for k, v in cells.items()})
    return out.getvalue()


def citation(summary):
    return "CookieGuard AI contributors, " + TITLE + ", " + summary["version"] + ", " + PAGE


def source_label(source):
    return "November 2026 study" if source["kind"] == "study" else source["id"]


def readme_text(view):
    c, sources = view["counts"], view["sources"]
    by_name = {n["name"]: n for n in view["names"]}
    example = by_name.get(EXAMPLE_NAME) or max(view["names"], key=lambda n: (n["observations"], n["name"]))
    example_json = "{\n" + ",\n".join("  " + json.dumps(k) + ": " + json.dumps(v, sort_keys=True)
                                     for k, v in sorted(example.items())) + "\n}"
    labels = c["labels"]
    lines = [
        "# " + TITLE, "",
        f"**Version {view['version']}** · {c['sources']} sources · {c['rows']:,} cookies · {c['sites']:,} websites · "
        f"{c['names']:,} cookie names · CC BY 4.0", "",
        "Every cookie name that websites have been seen setting in CookieGuard's crawls since November 2026, "
        "with what those websites declared each cookie to be for. One entry per name answers: how many websites "
        "set it, how many of them called it a tracker, when it was first and last seen, and how it is usually "
        "configured (`Secure`, `HttpOnly`, `SameSite`, lifetime). Search it at " + PAGE + ".", "",
        "The dataset grows with every weekly crawl. Each crawl visits websites that no earlier crawl visited, "
        "so a new version adds websites and, usually, a few hundred names not seen before. No cookie value is "
        "in any file.", "",
        "**How it differs from the other CookieGuard files**", "",
        "| File | What it is | Changes |", "|---|---|---|",
        "| this dataset | All 2026 observations, aggregated per cookie name | every weekly crawl |",
        "| `../known-cookie-names.json` | The lookup table CookieGuard checks before its model (2021 crawl, 2026 tuning crawl, Open Cookie Database) | only through a reviewed model release |",
        "| `../cookies-2026.jsonl`, `../releases/<date>/cookies.jsonl` | One row per observed cookie, for one crawl | never; each crawl is a new folder |",
        "",
        f"{c['namesNotInLookup']:,} of the {c['names']:,} names here are not in the lookup table, so CookieGuard "
        "would classify them with its model. Of all names, "
        f"{labels.get('tracker', 0):,} are declared mostly as trackers, {labels.get('not-tracker', 0):,} mostly "
        f"as not trackers, and {labels.get('tie', 0):,} have equal votes.", "",
        "## Files", "",
        "| File | Contents | URL |", "|---|---|---|",
        "| `cookie-names.json` | Header plus one entry per name; the full dataset | " + BASE + "cookie-names.json |",
        "| `cookie-names.csv` | The entries, one row per name, for spreadsheets | " + BASE + "cookie-names.csv |",
        "| `summary.json` | The header only: version, sources and totals | " + BASE + "summary.json |",
        "| `schema.json` | JSON Schema (draft 2020-12) for both JSON files | " + BASE + "schema.json |",
        "| `README.md` | This description, regenerated with the data | |", "",
        "These URLs always serve the latest version. To pin a version, use the repository copy at a fixed "
        "commit: `https://raw.githubusercontent.com/aiscihub/cookieguard-ai/<commit>/data/cumulative/cookie-names.json`, "
        "and record the file's `version` field.", "",
        "## Sources", "",
        "A source is the November 2026 study or one published crawl release.", "",
        "| Source | Kind | Published | Cookies | Websites | Names | New names | Not in lookup |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for s in sources:
        shown = f"{source_label(s)} (`{s['id']}`)" if s["kind"] == "study" else f"`{s['id']}`"
        lines.append(f"| {shown} | {s['kind']} | {s['createdAt'][:10]} | {s['rows']:,} | "
                     f"{s['sites']:,} | {s['names']:,} | {s['newNames']:,} | {s['namesNotInLookup']:,} |")
    lines += [
        "", "## Schema", "",
        "`cookie-names.json` is one object. `summary.json` is the same object without `names`. "
        "`schema.json` defines both, and a test checks every entry against it.", "",
        "### Header", "",
        "| Field | Type | Meaning |", "|---|---|---|",
        "| `schemaVersion` | integer | `1`. Raised only for changes that break readers |",
        "| `title` | string | `" + TITLE + "` |",
        "| `version` | string | `through <id>`, the newest source included |",
        "| `generated` | string | Publication time (ISO 8601, UTC) of the newest source |",
        "| `license` | string | `CC-BY-4.0` |",
        "| `note` | string | Short statement of provenance and limits |",
        "| `normalization` | string | The rule that turns a cookie name into `name` (below) |",
        "| `sources` | array | One object per source, oldest first: `id`, `kind` (`study`, `monthly`, `weekly`), `title`, "
        "`createdAt`, `rows`, `sites`, `names`, `newNames` (names no earlier source had), `rowsWithNewNames`, "
        "`namesNotInLookup`, `rawNamesWithheld`, and `cumulative` (`rows`, `sites`, `names` up to this source) |",
        "| `counts` | object | Totals: `sources`, `rows`, `sites`, `names`, `namesNotInLookup`, `rawNamesWithheld`, and "
        "`labels` (names per `label`) |",
        "| `names` | array | The entries, sorted by `name` (`cookie-names.json` only) |",
        "", "### Entry", "",
        "| Field | Type | Meaning |", "|---|---|---|",
        "| `name` | string | Normalized cookie name, the key of the entry |",
        "| `label` | `tracker` · `not-tracker` · `tie` | Majority of the two vote counts |",
        "| `trackerVotes` | integer | Observed cookies whose website declared them Analytics, Statistics or Advertising |",
        "| `notTrackerVotes` | integer | Observed cookies whose website declared them Necessary, Functional or Preference |",
        "| `observations` | integer | Observed cookies with this name; equals the two vote counts added |",
        "| `sites` | integer | Websites that set it. Can be below `observations` when one website sets several cookies with the same normalized name |",
        "| `perSource` | object | Observed cookies per source `id`; only sources that saw the name |",
        "| `firstSeen`, `lastSeen` | string | First and last source `id` that saw it |",
        "| `inLookup` | boolean | Whether CookieGuard's lookup table matches at least one spelling, in the order CookieGuard uses: exact name, normalized name, Open Cookie Database exact, then prefix |",
        "| `secure`, `httpOnly`, `session` | integer | Observed cookies with the `Secure` flag, the `HttpOnly` flag, or no expiry |",
        "| `sameSite` | object | Observed cookies per `SameSite` value (`None`, `Lax`, `Strict`) |",
        "| `medianLifetimeSeconds` | integer or null | Median lifetime of the persistent cookies; null when all were session cookies |",
        "| `categories` | object | Observed cookies per category the websites declared (`advertising`, `analytics`, `statistics`, `necessary`, `functional`, `preference`) |",
        "| `rawNames` | array of [string, integer] | Up to five most common exact spellings, with counts |",
        "| `rawNameCount` | integer | Distinct exact spellings listed in the data |",
        "| `rawNamesWithheld` | integer, optional | Present when some spellings look like a credential (for example a PostHog cookie carrying its project key). They are counted everywhere but never listed |",
        "| `domains` | array of [string, integer] | Up to three most common cookie domains, with counts |",
        "", "Normalization: " + NORMALIZATION + ". So `_ga_ABC123XYZ` becomes `_ga_#`, and `ConsolidatedConsent` "
        "becomes `consolidatedconsent`.", "",
        "### Example entry", "",
        "```json", example_json, "```", "",
        "### CSV columns", "",
        "The CSV has one row per entry. Columns that differ from the JSON: `normalizedName` is `name`; `sources` "
        "is the number of sources that saw it; `sameSiteNone`, `sameSiteLax` and `sameSiteStrict` split `sameSite`; "
        "`categories` is `category:count` pairs joined by `;`; `rawNames` and `domains` are the values joined by `;`, "
        "without counts; `medianLifetimeSeconds` is empty for session-only names. A cell that starts with `=`, `+`, "
        "`-` or `@` gets a leading apostrophe so spreadsheets do not run it as a formula. Use the JSON when exact "
        "names matter.",
        "", "## Use it", "",
        "Look a cookie up by normalizing its name first. Python, standard library only:", "",
        "```python",
        "import json, re, urllib.request",
        "",
        "URL = \"" + BASE + "cookie-names.json\"",
        "data = json.load(urllib.request.urlopen(URL))",
        "names = {entry[\"name\"]: entry for entry in data[\"names\"]}",
        "",
        "def normalize(name):",
        "    pieces = re.split(r\"([_.-])\", name.strip().lower())",
        "    out = []",
        "    for piece in pieces:",
        "        mixed = len(piece) >= 6 and re.search(\"[a-z]\", piece) and re.search(\"[0-9]\", piece)",
        "        hexy = len(piece) >= 8 and re.fullmatch(\"[0-9a-f]+\", piece) and re.search(\"[a-f]\", piece)",
        "        out.append(\"#\" if mixed or hexy else piece)",
        "    return re.sub(r\"\\d+\", \"0\", \"\".join(out))",
        "",
        "entry = names.get(normalize(\"_ga_ABC123XYZ\"))  # the \"_ga_#\" entry",
        "if entry:",
        "    share = entry[\"trackerVotes\"] / entry[\"observations\"]",
        "    print(entry[\"label\"], f\"{share:.0%} declared tracker on {entry['sites']} websites\")",
        "```", "",
        "pandas, for analysis:", "",
        "```python",
        "import pandas as pd",
        "",
        "df = pd.read_csv(\"" + BASE + "cookie-names.csv\",",
        "                 keep_default_na=False, na_values={\"medianLifetimeSeconds\": [\"\"]})",
        "df[\"trackerShare\"] = df.trackerVotes / df.observations",
        "# Names declared as trackers by at least 90% of at least 10 websites",
        "common = df[(df.sites >= 10) & (df.trackerShare >= 0.9)].sort_values(\"sites\", ascending=False)",
        "```", "",
        "`keep_default_na=False` keeps cookies literally named `null` or `NA` as text.", "",
        "JavaScript, in a browser or Node 18+:", "",
        "```js",
        "const data = await (await fetch(\"" + BASE + "cookie-names.json\")).json();",
        "const byName = new Map(data.names.map(entry => [entry.name, entry]));",
        "const normalize = name => name.trim().toLowerCase().split(/([_.-])/).map(piece =>",
        "  /^[_.-]$/.test(piece) ? piece",
        "    : (piece.length >= 6 && /[a-z]/.test(piece) && /[0-9]/.test(piece)) ||",
        "      (piece.length >= 8 && /^[0-9a-f]+$/.test(piece) && /[a-f]/.test(piece)) ? \"#\" : piece",
        ").join(\"\").replace(/\\d+/g, \"0\");",
        "console.log(byName.get(normalize(\"__cf_bm\")));",
        "```", "",
        "Command line, with `curl` and `jq`:", "",
        "```sh",
        "curl -s " + BASE + "cookie-names.json -o cookie-names.json",
        "# One name",
        "jq '.names[] | select(.name == \"__cf_bm\") | {label, trackerVotes, notTrackerVotes, sites}' cookie-names.json",
        "# Names first seen in the newest source",
        "jq -r '.sources[-1].id as $newest | .names[] | select(.firstSeen == $newest) | .name' cookie-names.json",
        "```",
        "", "## Reading the votes", "",
        "- A vote is one cookie on one website, labeled by that website's own consent banner. Websites disagree: "
        "`__cf_bm` is declared both ways. Use the two vote counts, not only `label`.",
        "- Weigh evidence by `sites`. A name seen on one or two websites says little; a threshold such as at least "
        "five websites and at least 80% agreement is a reasonable start.",
        "- `label` can differ from the lookup table, which also counts a 2021 crawl. Both are kept on purpose: this "
        "dataset shows current declarations, the lookup shows what CookieGuard uses.",
        "- To compare sources, use `perSource` together with the per-source files in `../releases/` (see Limits).",
        "", "## How it is maintained", "",
        "Each weekly crawl samples websites from the Tranco top 100,000 that no earlier crawl visited. After a crawl "
        "passes its privacy and health gates, `refresh/cumulative.py` rebuilds this folder from the November 2026 "
        "study and every published release in `../releases/index.json`, and the weekly data pull request publishes it "
        "with the new release. The privacy audit scans every file here. The same inputs always give the same files, "
        "and `refresh/tests/test_cumulative.py` fails if this folder does not match the published releases or the "
        "schema. Earlier versions are in the repository history (" + REPO + "/commits/main/data/cumulative).",
        "", "## Limits", "",
        "- Labels are website declarations, not measured tracking behavior.",
        "- Only websites running Cookiebot or OneTrust with a usable declaration are represented, about 3 to 5% of "
        "the websites each crawl attempts.",
        "- Each crawl visits a website once, after accepting all cookies, from one location. Cookies set only after "
        "login or other interaction are absent.",
        "- The study used a Chrome user agent. The weekly crawls identify themselves as CookieGuardResearch/1.0 and "
        "run from datacenter addresses, which some consent managers may treat differently.",
        "- This dataset does not change CookieGuard's lookup or model. Those update only through a reviewed model release.",
        "", "## License and citation", "",
        "CC BY 4.0. Cite as:", "",
        "> " + citation(view), "",
        "Name the version you used. Site ranks come from the Tranco list (Le Pochat et al., NDSS 2019); each "
        "release names its list ID. Questions and corrections: " + REPO + "/issues.", "",
    ]
    return "\n".join(lines)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    tmp.replace(path)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root", type=Path, default=ROOT)
    p.add_argument("--out", type=Path, default=None, help="default: <root>/data/cumulative")
    a = p.parse_args(argv)
    out = a.out or a.root / "data/cumulative"
    view, summary = build(a.root)
    if not structural(view) or not structural(summary):
        raise ValueError("structural-privacy-check-failed")
    # Compact names file: the database page downloads it on every visit.
    write(out / "cookie-names.json", json.dumps(view, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
    write(out / "cookie-names.csv", csv_text(view))
    write(out / "summary.json", json.dumps(summary, sort_keys=True, indent=2, allow_nan=False) + "\n")
    write(out / "README.md", readme_text(view))
    print(json.dumps({"stage": "cumulative", **summary["counts"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
