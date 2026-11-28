"""Cumulative name view: fixture builds plus a freshness check of the committed view."""
import csv
import io
import json
import re
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ROOT  # noqa: E402
from privacy_audit import check_file  # noqa: E402
import cumulative  # noqa: E402

SCHEMA = json.loads((ROOT / 'data/cumulative/schema.json').read_text())
TYPES = {'object': dict, 'array': list, 'string': str, 'boolean': bool, 'null': type(None)}


def violations(node, schema, path='$'):
    """The subset of JSON Schema 2020-12 that schema.json uses; CI has no jsonschema package."""
    if '$ref' in schema:
        schema = SCHEMA['$defs'][schema['$ref'].rsplit('/', 1)[1]]
    found = []
    for part in schema.get('allOf', []):
        found += violations(node, part, path)
    if 'const' in schema and node != schema['const']:
        found.append(path + ' const')
    if 'enum' in schema and node not in schema['enum']:
        found.append(path + ' enum')
    if 'type' in schema:
        allowed = schema['type'] if isinstance(schema['type'], list) else [schema['type']]
        def fits(kind):
            if kind == 'integer':
                return isinstance(node, int) and not isinstance(node, bool)
            if kind == 'number':
                return isinstance(node, (int, float)) and not isinstance(node, bool)
            return isinstance(node, TYPES[kind])
        if not any(fits(k) for k in allowed):
            return found + [path + ' type']
    if isinstance(node, (int, float)) and not isinstance(node, bool) and node < schema.get('minimum', node):
        found.append(path + ' minimum')
    if isinstance(node, str) and 'pattern' in schema and not re.search(schema['pattern'], node):
        found.append(path + ' pattern')
    if isinstance(node, dict):
        found += [path + ' missing ' + k for k in schema.get('required', []) if k not in node]
        props = schema.get('properties', {})
        for key, value in node.items():
            if key in props:
                found += violations(value, props[key], path + '.' + key)
            elif schema.get('additionalProperties') is False:
                found.append(path + ' extra ' + key)
            elif isinstance(schema.get('additionalProperties'), dict):
                found += violations(value, schema['additionalProperties'], path + '.' + key)
    if isinstance(node, list):
        if len(node) < schema.get('minItems', 0) or len(node) > schema.get('maxItems', len(node)):
            found.append(path + ' length')
        prefix = schema.get('prefixItems', [])
        for i, value in enumerate(node):
            if i < len(prefix):
                found += violations(value, prefix[i], f'{path}[{i}]')
            elif schema.get('items') is False:
                found.append(f'{path}[{i}] extra item')
            elif isinstance(schema.get('items'), dict):
                found += violations(value, schema['items'], f'{path}[{i}]')
    return found


def invariants(view):
    """Facts the README promises readers."""
    ids = [s['id'] for s in view['sources']]
    bad = []
    for n in view['names']:
        if n['trackerVotes'] + n['notTrackerVotes'] != n['observations'] or sum(n['perSource'].values()) != n['observations']:
            bad.append(n['name'] + ' counts')
        if n['sites'] > n['observations'] or max(n['secure'], n['httpOnly'], n['session']) > n['observations']:
            bad.append(n['name'] + ' bounds')
        seen = [i for i in ids if i in n['perSource']]
        if not seen or (n['firstSeen'], n['lastSeen']) != (seen[0], seen[-1]) or set(n['perSource']) - set(ids):
            bad.append(n['name'] + ' sources')
    if [n['name'] for n in view['names']] != sorted({n['name'] for n in view['names']}):
        bad.append('names not sorted or not unique')
    if sum(s['rows'] for s in view['sources']) != view['counts']['rows'] or view['counts']['names'] != len(view['names']):
        bad.append('totals')
    return bad

KEY_LIKE = 'ph_' + 'phc_' + 'A1b2C3d4E5f6G7h8I9j0K1l2' + '_posthog'


def row(rank, name, normalized, label, **extra):
    base = {'crawl': 'weekly', 'rank': rank, 'cmp': 'onetrust', 'declaredCategory':
            'advertising' if label == 'tracker' else 'necessary', 'declaredGroup': 'C0004',
            'name': name, 'normalizedName': normalized, 'domain': '.example.com', 'path': '/',
            'label': label, 'secure': True, 'httpOnly': False, 'sameSite': 'None', 'hostOnly': False,
            'session': False, 'lifetimeSeconds': 86400.0, 'valueLength': 4,
            'valueCharacterSet': 'digits', 'declarationMatch': 'onetrust-json', 'features': [0] * 38}
    base.update(extra)
    return base


def fixture(root):
    data = root / 'data'
    (data / 'releases/2026-11').mkdir(parents=True)
    (data / 'releases/2026-11-23').mkdir(parents=True)
    (data / 'releases/2026-11-30').mkdir(parents=True)
    study = [row(1, '_ga', '_ga', 'tracker'), row(2, '_ga', '_ga', 'tracker'), row(2, 'sid', 'sid', 'not-tracker')]
    monthly = [row(10, '_ga', '_ga', 'tracker'), row(11, '=cmd', '=cmd', 'tracker'),
               row(11, KEY_LIKE, 'ph_phc_#_posthog', 'tracker')]
    weekly = [row(10, 'Tie', 'tie', 'tracker'), row(11, 'tie', 'tie', 'not-tracker', session=True,
                                                    lifetimeSeconds=None)]
    dry = [row(99, 'dry_only', 'dry_only', 'tracker')]
    for path, rows in [('cookies-2026.jsonl', study), ('releases/2026-11/cookies.jsonl', monthly),
                       ('releases/2026-11-23/cookies.jsonl', weekly), ('releases/2026-11-30/cookies.jsonl', dry)]:
        (data / path).write_text(''.join(json.dumps(r) + '\n' for r in rows))
    (data / 'releases/index.json').write_text(json.dumps({'schemaVersion': 1, 'releases': [
        {'id': '2026-11-30', 'kind': 'weekly', 'title': 'Dry', 'createdAt': '2026-12-01T00:00:00Z',
         'dryRun': True, 'path': 'data/releases/2026-11-30/', 'rows': 1, 'sites': 1},
        {'id': '2026-11-23', 'kind': 'weekly', 'title': 'Weekly', 'createdAt': '2026-11-27T00:00:00Z',
         'dryRun': False, 'path': 'data/releases/2026-11-23/', 'rows': 2, 'sites': 2},
        {'id': '2026-11', 'kind': 'monthly', 'title': 'Monthly', 'createdAt': '2026-11-14T00:00:00Z',
         'dryRun': False, 'path': 'data/releases/2026-11/', 'rows': 3, 'sites': 2},
        {'id': '2026-11-study', 'kind': 'study', 'title': 'Study', 'createdAt': '2026-11-13T00:00:00Z',
         'dryRun': False, 'path': 'data/', 'jsonl': 'data/cookies-2026.jsonl', 'rows': 3, 'sites': 2}]}))
    (data / 'known-cookie-names.json').write_text(json.dumps({
        'cookieguard': {'raw': [{'name': '_ga'}], 'normalized': [{'name': 'sid'}]},
        'ocd': [{'name': 'Ti', 'match': 'prefix'}]}))


class CumulativeTests(unittest.TestCase):
    def build(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        fixture(root)
        self.assertEqual(cumulative.main(['--root', str(root)]), 0)
        out = root / 'data/cumulative'
        return root, out, json.loads((out / 'cookie-names.json').read_text()), json.loads((out / 'summary.json').read_text())

    def test_sources_in_time_order_without_dry_runs(self):
        _, _, view, summary = self.build()
        self.assertEqual([s['id'] for s in view['sources']], ['2026-11-study', '2026-11', '2026-11-23'])
        self.assertNotIn('dry_only', {n['name'] for n in view['names']})
        rows = [(s['id'], s['rows'], s['sites'], s['newNames'], s['cumulative']) for s in summary['sources']]
        self.assertEqual(rows, [('2026-11-study', 3, 2, 2, {'rows': 3, 'sites': 2, 'names': 2}),
                                ('2026-11', 3, 2, 2, {'rows': 6, 'sites': 4, 'names': 4}),
                                ('2026-11-23', 2, 2, 1, {'rows': 8, 'sites': 6, 'names': 5})])

    def test_votes_sites_lookup_and_ties(self):
        _, _, view, _ = self.build()
        by = {n['name']: n for n in view['names']}
        ga = by['_ga']
        self.assertEqual((ga['observations'], ga['sites'], ga['firstSeen'], ga['lastSeen']), (3, 3, '2026-11-study', '2026-11'))
        self.assertEqual(ga['perSource'], {'2026-11-study': 2, '2026-11': 1})
        self.assertTrue(ga['inLookup'] and by['sid']['inLookup'])
        self.assertTrue(by['tie']['inLookup'])  # 'Tie' matches the OCD prefix 'Ti'
        self.assertFalse(by['=cmd']['inLookup'])
        self.assertEqual((by['tie']['label'], by['tie']['session'], by['tie']['medianLifetimeSeconds']), ('tie', 1, 86400))
        self.assertEqual(by['tie']['rawNames'], [['Tie', 1], ['tie', 1]])

    def test_credential_like_raw_name_is_counted_but_never_written(self):
        root, out, view, summary = self.build()
        entry = {n['name']: n for n in view['names']}['ph_phc_#_posthog']
        self.assertEqual((entry['observations'], entry['rawNames'], entry['rawNamesWithheld']), (1, [], 1))
        self.assertEqual(summary['counts']['rawNamesWithheld'], 1)
        for path in out.iterdir():
            self.assertNotIn(KEY_LIKE, path.read_text())
            self.assertTrue(check_file(path), path.name)

    def test_csv_escapes_formulas_and_build_is_deterministic(self):
        root, out, _, _ = self.build()
        first = {p.name: p.read_bytes() for p in out.iterdir()}
        cumulative.main(['--root', str(root)])
        self.assertEqual(first, {p.name: p.read_bytes() for p in out.iterdir()})
        cells = {r['normalizedName']: r for r in csv.DictReader(io.StringIO(first['cookie-names.csv'].decode()))}
        self.assertIn("'=cmd", cells)

    def test_readme_names_the_version_crawls_and_citation(self):
        _, out, view, _ = self.build()
        text = (out / 'README.md').read_text()
        self.assertEqual(view['version'], 'through 2026-11-23')
        self.assertIn('**Version through 2026-11-23** · 3 sources · 8 cookies · 6 websites · 5 cookie names', text)
        self.assertIn('| November 2026 study (`2026-11-study`) | study | 2026-11-13 | 3 | 2 | 2 | 2 | 0 |', text)
        self.assertIn('| `2026-11-23` | weekly | 2026-11-27 | 2 | 2 | 1 | 1 | 0 |', text)
        for heading in ['## Files', '## Schema', '### Entry', '## Use it', '## Reading the votes',
                        '## How it is maintained', '## Limits', '## License and citation']:
            self.assertIn(heading, text)
        self.assertIn('CookieGuard AI contributors, CookieGuard cumulative cookie names, through 2026-11-23,', text)
        self.assertNotIn('2026-11-30', text)

    def test_fixture_matches_schema_and_invariants(self):
        _, _, view, summary = self.build()
        self.assertEqual(violations(view, SCHEMA), [])
        self.assertEqual(violations(summary, SCHEMA), [])
        self.assertEqual(invariants(view), [])
        self.assertEqual(summary, {k: v for k, v in view.items() if k != 'names'})

    def test_validator_rejects_schema_breaks(self):
        _, _, view, _ = self.build()
        entry = dict(view['names'][0])
        for change in [{'label': 'maybe'}, {'observations': 0}, {'rawNames': [['a', 1, 2]]},
                       {'domains': [['a', 1]] * 4}, {'extra': 1}, {'inLookup': 1}]:
            with self.subTest(change=change):
                self.assertNotEqual(violations({**view, 'names': [{**entry, **change}]}, SCHEMA), [])
        missing = {k: v for k, v in entry.items() if k != 'sites'}
        self.assertNotEqual(violations({**view, 'names': [missing]}, SCHEMA), [])

    def test_unsafe_release_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            fixture(root)
            index = json.loads((root / 'data/releases/index.json').read_text())
            index['releases'][1]['path'] = 'data/../../outside/'
            (root / 'data/releases/index.json').write_text(json.dumps(index))
            with self.assertRaises(ValueError):
                cumulative.build(root)

    def test_committed_dataset_matches_schema_and_invariants(self):
        view = json.loads((ROOT / 'data/cumulative/cookie-names.json').read_text())
        summary = json.loads((ROOT / 'data/cumulative/summary.json').read_text())
        self.assertEqual(violations(view, SCHEMA), [])
        self.assertEqual(violations(summary, SCHEMA), [])
        self.assertEqual(invariants(view), [])

    def test_committed_view_matches_published_releases(self):
        """A release added without rebuilding data/cumulative/ fails here."""
        committed = ROOT / 'data/cumulative'
        with tempfile.TemporaryDirectory() as temp:
            cumulative.main(['--root', str(ROOT), '--out', temp])
            for name in ['cookie-names.json', 'cookie-names.csv', 'summary.json', 'README.md']:
                with self.subTest(name=name):
                    self.assertEqual((committed / name).read_bytes(), (Path(temp) / name).read_bytes())


if __name__ == '__main__':
    unittest.main()
