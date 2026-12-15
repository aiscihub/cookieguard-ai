"""Synthetic observations and in-memory GitHub/browser responses only; no public visits."""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import yaml
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ci
import merge
from common import ROOT, load, normalize_name, sha, write_json
from health import assess_coverage, assess_health, exclusion_report, included_privacy_passed
from privacy_audit import check_file, receipt_audit

PRIVACY = {'passed': True, 'structuralPassed': True, 'crossScanPassed': True}

def make_run(root, missing=(14,), failed=(2,), reason='privacy-rejected'):
    run = root / 'refresh/.work/run'
    sites = [{'siteId': 'site-' + str(i), 'rank': i, 'domain': 'site' + str(i) + '.example',
              'shard': (i - 1) // 10 + 1} for i in range(1, 161)]
    frame = {'month': '2026-11', 'shards': 16, 'sites': 160, 'frame': sites, 'dryRun': False,
             'trancoListId': 'FIXTURE', 'trancoSha256': '0' * 64}
    write_json(run / 'frame.json', frame)
    (run / 'exclusions.txt').write_text('historical.example\n')
    state = root / 'refresh/state/crawled_domains.txt'
    state.parent.mkdir(parents=True)
    state.write_text('historical.example\n')
    for shard in range(1, 17):
        if shard in missing:
            continue
        folder = run / 'shards' / ('shard-' + str(shard))
        folder.mkdir(parents=True)
        selected = [site for site in sites if site['shard'] == shard]
        row = {'crawl': 'monthly', 'rank': selected[0]['rank'], 'cmp': 'cookiebot',
               'declaredCategory': 'statistics', 'declaredGroup': 'statistics', 'name': 'metrics_id',
               'normalizedName': normalize_name('metrics_id'), 'domain': selected[0]['domain'],
               'path': '/', 'label': 'tracker', 'secure': True, 'httpOnly': False, 'sameSite': 'Lax',
               'hostOnly': True, 'session': True, 'lifetimeSeconds': None, 'valueLength': 10,
               'valueCharacterSet': 'letters', 'declarationMatch': 'exact', 'features': [0] * 38,
               'crawlDate': '2026-11-14T00:00:00Z', 'trancoListId': 'FIXTURE'}
        if shard in failed:
            row['path'] = '/failed-shard-payload-sentinel'
        (folder / 'cookies.jsonl').write_text(json.dumps(row) + '\n')
        observations = [{**site, 'status': 'usable' if i == 0 else 'no-supported-cmp', 'visited': True,
                         'robotsStatus': 'allowed', 'cmp': 'cookiebot' if i == 0 else 'none'}
                        for i, site in enumerate(selected)]
        write_json(folder / 'attempts.json', observations)
        receipt = {'frameSha256': sha(run / 'frame.json'), 'shard': shard, 'of': 16, 'month': frame['month'],
                   'privacy': PRIVACY, 'attempted': 10, 'visitedSites': 10, 'rows': 1,
                   'engineSha256': sha(ROOT / 'packages/core/vendor/engine.cjs'),
                   'featureNames': load(ROOT / 'refresh/reference/feature_names.json')['featureNames'],
                   'rowsSha256': sha(folder / 'cookies.jsonl'), 'attemptsSha256': sha(folder / 'attempts.json')}
        if shard in failed:
            receipt = {k: receipt[k] for k in ['frameSha256', 'shard', 'of', 'month']}
            receipt.update(status='failed-closed', privacy={'passed': False})
            if reason is not None:
                receipt['reasonCode'] = reason
        write_json(folder / 'receipt.json', receipt)
    write_json(run / 'workflow.json', {'month': frame['month'], 'dryRun': False, 'firstRealRun': True,
                                     'reservationBranch': 'refresh/reservations/2026-11', 'sourceCommit': 'a' * 40})
    write_json(root / 'data/releases/index.json', {'releases': []})
    return run

def do_merge(root, run):
    argv = ['merge.py', '--run', str(run), '--releases', str(root / 'data/releases'),
            '--state', str(root / 'refresh/state/crawled_domains.txt')]
    with patch.object(sys, 'argv', argv), contextlib.redirect_stdout(io.StringIO()):
        merge.main()
    return load(root / 'data/releases/2026-11/manifest.json')

def fake_publish(root, run, manifest):
    write_json(run / 'privacy-audit.json', {'passed': True, 'files': []})
    write_json(run / 'gate.json', {'gates': {'Health': assess_health(manifest)},
                                 'eligibleForModelPR': False, 'allGatesPassed': False})
    (run / 'REPORT.md').write_text('\n'.join(exclusion_report(manifest)))
    with patch('ci.ROOT', root), patch('ci.RUN', run), patch('ci.action_only', return_value='fixture/repo'), \
         patch('ci.git', return_value='a' * 40), patch('ci.create_branch', return_value='b' * 40) as branch, \
         patch('ci.gh', return_value='https://github.com/fixture/repo/pull/1') as remote:
        if assess_coverage(manifest)['passed']:
            ci.publish()
            branch.assert_called_once()
            create = next(call.args for call in remote.call_args_list if call.args[:2] == ('pr', 'create'))
            assert '--draft' in create
        else:
            with unittest.TestCase().assertRaisesRegex(ValueError, 'too-many-excluded-sites'):
                ci.publish()
            branch.assert_not_called()
            remote.assert_not_called()

class ExportedNameTests(unittest.TestCase):
    def test_credential_shaped_name_is_merged_only_in_normalized_form(self):
        from common import validate_row
        raw = 'ph_' + 'ph' + 'c_' + 'aB3dE5' * 7 + '_posthog'
        row = {'crawl': 'weekly', 'rank': 1, 'cmp': 'onetrust', 'declaredCategory': 'necessary',
               'declaredGroup': 'C0001', 'name': 'ph_phc_#_posthog', 'normalizedName': normalize_name(raw),
               'domain': 'fixture.example', 'path': '/', 'label': 'not-tracker', 'secure': True,
               'httpOnly': False, 'sameSite': 'Lax', 'hostOnly': True, 'session': False,
               'lifetimeSeconds': 10.0, 'valueLength': 10, 'valueCharacterSet': 'other',
               'declarationMatch': 'onetrust-json', 'features': [0] * 38,
               'crawlDate': '2026-11-30T00:00:00Z', 'trancoListId': 'FIXTURE'}
        validate_row(row)
        with self.assertRaises(ValueError):
            validate_row({**row, 'name': raw})

class ShardTests(unittest.TestCase):
    def temp_root(self):
        temp = tempfile.TemporaryDirectory(prefix='shard-test-', dir=ROOT / 'refresh/.work')
        self.addCleanup(temp.cleanup)
        return Path(temp.name)

    def test_missing_and_failed_shards_are_excluded_and_rest_publish(self):
        root = self.temp_root(); run = make_run(root)
        manifest = do_merge(root, run)
        self.assertEqual(manifest['excludedShards'], [
            {'shard': 2, 'sites': 10, 'reasonCode': 'privacy-rejected'},
            {'shard': 14, 'sites': 10, 'reasonCode': 'missing-shard'}])
        self.assertEqual((manifest['attempted'], manifest['excludedSites'], manifest['rows']), (140, 20, 14))
        self.assertFalse(manifest['complete'])
        self.assertTrue(manifest['privacyPassed'])
        self.assertTrue(included_privacy_passed(manifest))
        self.assertTrue(assess_coverage(manifest)['passed'])
        self.assertEqual(assess_health(manifest)['attemptedSites'], 140)
        self.assertEqual(assess_health(manifest)['visitedSites'], 140)
        self.assertTrue(receipt_audit(run, manifest))
        fake_publish(root, run, manifest)
        report = (run / 'REPORT.md').read_text()
        self.assertIn('| 2 | 10 | privacy-rejected |', report)
        self.assertIn('| 14 | 10 | missing-shard |', report)
        self.assertEqual(len((root / 'refresh/state/crawled_domains.txt').read_text().splitlines()), 161)

    def test_failed_rows_never_enter_any_retained_artifact(self):
        root = self.temp_root(); run = make_run(root)
        manifest = do_merge(root, run)
        self.assertFalse((run / 'shards/shard-2').exists())
        for path in root.rglob('*'):
            if path.is_file():
                self.assertNotIn(b'failed-shard-payload-sentinel', path.read_bytes())
                self.assertTrue(check_file(path))
        self.assertTrue(receipt_audit(run, manifest))

    def test_four_of_sixteen_allowed_but_five_fail_even_when_health_passes(self):
        for count in (4, 5):
            with self.subTest(excluded=count):
                root = self.temp_root(); run = make_run(root, missing=tuple(range(1, count + 1)), failed=())
                manifest = do_merge(root, run)
                self.assertTrue(assess_health(manifest)['passed'])
                self.assertEqual(assess_coverage(manifest)['passed'], count == 4)
                self.assertEqual(manifest['coveragePassed'], count == 4)
                fake_publish(root, run, manifest)

    def test_coverage_counts_sites_not_shards_and_no_included_shards_fails(self):
        manifest = {'planned': 100, 'attempted': 74, 'excludedSites': 26, 'plannedShards': 4,
                    'includedShards': [1, 2, 3], 'excludedShards': [{'shard': 4, 'sites': 26, 'reasonCode': 'missing-shard'}]}
        self.assertFalse(assess_coverage(manifest)['passed'])
        root = self.temp_root(); run = make_run(root, missing=tuple(range(1, 17)), failed=())
        empty = do_merge(root, run)
        self.assertEqual(empty['rows'], 0)
        self.assertFalse(empty['privacyPassed'])
        self.assertFalse(assess_coverage(empty)['passed'])

    def test_audit_rejects_changed_included_payload_or_reintroduced_excluded_folder(self):
        root = self.temp_root(); run = make_run(root)
        manifest = do_merge(root, run)
        path = run / 'shards/shard-1/cookies.jsonl'
        original = path.read_text()
        path.write_text(original + '\n')
        self.assertFalse(receipt_audit(run, manifest))
        path.write_text(original)
        (run / 'shards/shard-2').mkdir()
        self.assertFalse(receipt_audit(run, manifest))

    def test_legacy_failure_is_reported_without_guessing_cause(self):
        root = self.temp_root(); run = make_run(root, reason=None)
        manifest = do_merge(root, run)
        self.assertEqual(manifest['excludedShards'][0]['reasonCode'], 'failed-closed')
        self.assertIn('no cause is inferred', '\n'.join(exclusion_report(manifest)))

    def test_included_receipt_requires_cross_scan_and_structural_evidence(self):
        for field in ['crossScanPassed', 'structuralPassed']:
            root = self.temp_root(); run = make_run(root)
            path = run / 'shards/shard-1/receipt.json'; receipt = load(path)
            del receipt['privacy'][field]
            write_json(path, receipt)
            with self.assertRaisesRegex(ValueError, 'missing-shard-privacy-evidence'):
                do_merge(root, run)
            self.assertFalse((root / 'data/releases/2026-11').exists())

class ResumeAuthorizationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name); self.run = make_run(self.root, missing=tuple(range(1, 17)), failed=())
        self.dest = self.root / 'resumed'
        self.event = self.root / 'event.json'
        write_json(self.event, {'inputs': {'resume_run': '43627693953', 'dry_run': 'true'}})
        self.remote_frame = (self.run / 'frame.json').read_bytes()
        self.refs, self.git_calls, self.gh_calls = set(), [], []
        self.stack = contextlib.ExitStack(); self.addCleanup(self.stack.close)
        for target, value in [('ci.ROOT', self.root), ('ci.RUN', self.dest), ('ci.SOURCE', self.run)]:
            self.stack.enter_context(patch(target, value))
        self.stack.enter_context(patch('ci.action_only', return_value='fixture/repo'))
        self.stack.enter_context(patch('ci.git', side_effect=self.git))
        self.stack.enter_context(patch('ci.gh', side_effect=self.gh))
        self.quiet = self.stack.enter_context(patch('ci.quiet', side_effect=AssertionError('unexpected-subprocess')))
        self.stack.enter_context(patch.dict(os.environ, {'GITHUB_EVENT_PATH': str(self.event),
            'GITHUB_OUTPUT': str(self.root / 'output.txt')}))

    def gh(self, *args, **kwargs):
        self.gh_calls.append(args)
        if 'matching-refs' in args[1]:
            return '\n'.join(sorted(self.refs))
        self.assertTrue(kwargs.get('raw'))
        self.assertIn('Accept: application/vnd.github.raw+json', args)
        return self.remote_frame

    def git(self, *args, **kwargs):
        self.git_calls.append(args)
        if 'push' in args:
            ref = args[-1].split(':', 1)[1]
            self.assertIn('--force-with-lease=' + ref + ':', args)
            if ref in self.refs:
                raise ValueError('subprocess-failed')
            self.refs.add(ref)
        return 'b' * 40

    def test_resume_uses_exact_real_reservation_without_crawl_and_preserves_first_draft(self):
        ci.resume()
        self.assertEqual(self.refs, {'refs/heads/refresh/resumes/43627693953'})
        self.assertEqual((self.run / 'frame.json').read_bytes(), self.remote_frame)
        self.assertTrue(load(self.dest / 'workflow.json')['firstRealRun'])
        self.assertEqual(load(self.dest / 'workflow.json')['sourceCommit'], 'b' * 40)
        self.assertEqual(load(self.dest / 'resume.json')['sourceCommit'], 'a' * 40)
        self.assertIn('ref=refresh/reservations/2026-11', self.gh_calls[1][1])
        self.assertTrue((self.root / 'output.txt').read_text().startswith('month=2026-11\ndry_run=false\n'))
        self.quiet.assert_not_called()
        self.assertIn('first-run PR is a draft', ci.pr_body('data', True, {'gates': {'Health': {'passed': True}}}, ''))

    def test_raw_reservation_supports_a_frame_over_one_megabyte(self):
        frame = load(self.run / 'frame.json')
        frame['sampling'] = 'synthetic-metadata ' * 70000
        write_json(self.run / 'frame.json', frame)
        self.remote_frame = (self.run / 'frame.json').read_bytes()
        self.assertGreater(len(self.remote_frame), 1024 * 1024)
        ci.resume()
        self.assertEqual((self.run / 'frame.json').read_bytes(), self.remote_frame)

    def test_resume_refuses_mismatched_frame_before_reserving(self):
        changed = load(self.run / 'frame.json'); changed['frame'][0]['domain'] = 'different.example'
        write_json(self.run / 'frame.json', changed)
        with self.assertRaisesRegex(ValueError, 'resume-reservation-mismatch'):
            ci.resume()
        self.assertFalse(self.refs)
        self.assertFalse(self.git_calls)

    def test_resume_refuses_pilot_even_if_bytes_match(self):
        frame = load(self.run / 'frame.json'); frame['dryRun'] = True
        write_json(self.run / 'frame.json', frame)
        self.remote_frame = (self.run / 'frame.json').read_bytes()
        with self.assertRaisesRegex(ValueError, 'resume-reservation-mismatch'):
            ci.resume()
        self.assertFalse(self.refs)

    def test_second_resume_refused_and_no_overwrite_guard_also_stops_race(self):
        ci.resume()
        with self.assertRaisesRegex(ValueError, 'source-run-already-resumed'):
            ci.resume()
        with patch('ci.gh', side_effect=['', self.remote_frame]), patch('ci.RUN', self.root / 'race-resume'):
            with self.assertRaisesRegex(ValueError, 'subprocess-failed'):
                ci.resume()
        self.assertEqual(len(self.refs), 1)

    def test_prepare_rejects_resume_and_invalid_source_ids_never_call_remote(self):
        with self.assertRaisesRegex(ValueError, 'resume-cannot-prepare-new-frame'):
            ci.prepare()
        for value in ['', '0', '-1', '123/456', '1; command', 123]:
            write_json(self.event, {'inputs': {'resume_run': value}})
            with self.assertRaisesRegex(ValueError, 'invalid-source-run'):
                ci.resume()
        self.assertFalse(self.git_calls)
        self.assertFalse(self.gh_calls)
        self.quiet.assert_not_called()

class EvaluationRecoveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='evaluation-recovery-', dir=ROOT / 'refresh/.work')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        original = make_run(self.root)
        self.source, self.dest = self.root / 'source', self.root / 'evaluated'
        shutil.copytree(original, self.source / 'frame')
        for folder in list((self.source / 'frame/shards').iterdir()):
            if folder.name not in {'shard-1', 'shard-3'}:
                shutil.move(folder, self.source / folder.name)
        self.frame = self.source / 'frame/frame.json'
        self.reservation = self.frame.read_bytes()
        self.remote = {'status': 'completed', 'head_branch': 'main',
                       'path': '.github/workflows/monthly-refresh.yml', 'head_sha': 'a' * 40}
        self.event = self.root / 'event.json'
        write_json(self.event, {'inputs': {'evaluate_run': '43639821973'}})
        self.stack = contextlib.ExitStack(); self.addCleanup(self.stack.close)
        for target, value in [('ci.ROOT', self.root), ('ci.RUN', self.dest), ('ci.SOURCE', self.source)]:
            self.stack.enter_context(patch(target, value))
        self.stack.enter_context(patch('ci.action_only', return_value='fixture/repo'))
        self.git = self.stack.enter_context(patch('ci.git', return_value='b' * 40))
        self.gh = self.stack.enter_context(patch('ci.gh', side_effect=self.read_remote))
        self.stack.enter_context(patch('ci.create_branch', side_effect=AssertionError('unexpected-remote-write')))
        self.stack.enter_context(patch('ci.quiet', side_effect=AssertionError('unexpected-subprocess')))
        self.stack.enter_context(patch.dict(os.environ, {'GITHUB_EVENT_PATH': str(self.event),
            'GITHUB_OUTPUT': str(self.root / 'output.txt'), 'GITHUB_ENV': str(self.root / 'env.txt')}))

    def read_remote(self, *args, **kwargs):
        self.assertEqual(args[0], 'api')
        if args[1] == 'repos/fixture/repo/actions/runs/43639821973':
            return json.dumps(self.remote)
        self.assertEqual(args[1], 'repos/fixture/repo/contents/refresh/reservation.json?ref=refresh/reservations/2026-11')
        self.assertTrue(kwargs.get('raw'))
        return self.reservation

    def test_recovery_preserves_carried_shards_and_excludes_failed_rows_without_remote_writes(self):
        before = {p.relative_to(self.source): sha(p) for p in self.source.rglob('*') if p.is_file()}
        ci.recover()
        self.git.assert_called_once_with('rev-parse', 'HEAD')
        self.assertTrue(load(self.dest / 'workflow.json')['firstRealRun'])
        self.assertEqual(load(self.dest / 'workflow.json')['sourceCommit'], 'b' * 40)
        self.assertEqual(load(self.dest / 'recovery.json')['sourceCommit'], 'a' * 40)
        self.assertEqual((self.root / 'env.txt').read_text(), 'REFRESH_MONTH=2026-11\n')
        self.assertIn('dry_run=false', (self.root / 'output.txt').read_text())
        manifest = do_merge(self.root, self.dest)
        self.assertEqual((manifest['rows'], manifest['attempted']), (14, 140))
        self.assertTrue({1, 3, 16} <= set(manifest['includedShards']))
        self.assertEqual(manifest['excludedShards'], [
            {'shard': 2, 'sites': 10, 'reasonCode': 'privacy-rejected'},
            {'shard': 14, 'sites': 10, 'reasonCode': 'missing-shard'}])
        self.assertTrue(receipt_audit(self.dest, manifest))
        self.assertFalse((self.dest / 'shards/shard-2').exists())
        self.assertEqual(before, {p.relative_to(self.source): sha(p) for p in self.source.rglob('*') if p.is_file()})
        with self.assertRaisesRegex(ValueError, 'evaluation-output-already-exists'):
            ci.recover()

    def test_recovery_rejects_running_unrelated_or_changed_source(self):
        for key, value in [('status', 'in_progress'), ('head_branch', 'other'),
                           ('path', '.github/workflows/other.yml'), ('head_sha', 'c' * 40)]:
            with self.subTest(field=key), patch.dict(self.remote, {key: value}):
                with self.assertRaisesRegex(ValueError, 'evaluation-source-mismatch'):
                    ci.recover()
                self.assertFalse(self.dest.exists())
        self.reservation += b'\n'
        with self.assertRaisesRegex(ValueError, 'evaluation-source-mismatch'):
            ci.recover()
        self.assertFalse(self.dest.exists())

    def test_recovery_rejects_conflicting_inputs_without_remote_calls(self):
        for extra in [{'resume_run': '123'}, {'visited_prefix': '2=625'}, {'evaluate_run': '1;command'}]:
            write_json(self.event, {'inputs': {'evaluate_run': '43639821973', **extra}})
            with self.assertRaises(ValueError):
                ci.recover()
        self.gh.assert_not_called()
        self.git.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_recovery_does_not_bypass_included_shard_digest_validation(self):
        (self.source / 'shard-10/cookies.jsonl').write_text('[]\n')
        ci.recover()
        with self.assertRaisesRegex(ValueError, 'shard-digest-mismatch'):
            do_merge(self.root, self.dest)
        self.assertFalse((self.root / 'data/releases/2026-11').exists())

class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = yaml.load((ROOT / '.github/workflows/monthly-refresh.yml').read_text(), Loader=yaml.BaseLoader)

    def job_runs(self, name, context, statuses):
        job = self.workflow['jobs'][name]
        needs = job.get('needs', [])
        if isinstance(needs, str):
            needs = [needs]
        expression = job.get('if', 'true')
        # GitHub applies implicit success() to jobs unless a status function is present.
        if 'always()' not in expression and any(statuses.get(n) != 'success' for n in needs):
            return False
        values = dict(context)
        values.update({'needs.' + n + '.result': status for n, status in statuses.items()})
        expression = re.sub(r'(?:github|inputs|needs)\.[A-Za-z0-9_.]+', lambda m: repr(values.get(m[0], '')), expression)
        expression = expression.replace('always()', 'True').replace('&&', ' and ').replace('||', ' or ')
        return bool(eval(expression, {'__builtins__': {}}, {'true': True, 'false': False}))

    def test_resume_skips_sampling_and_runs_only_the_pending_shard_matrix(self):
        context = {'github.ref': 'refs/heads/main', 'github.run_attempt': 1, 'inputs.resume_run': '43627693953',
                   'needs.resume.outputs.dry_run': 'false', 'needs.resume.outputs.has_work': 'true'}
        statuses = {'frame': 'skipped', 'crawl': 'skipped', 'resume': 'success', 'resume_crawl': 'success', 'evaluate': 'success'}
        self.assertFalse(self.job_runs('frame', context, statuses))
        self.assertFalse(self.job_runs('crawl', context, statuses))
        for job in ['resume', 'resume_crawl', 'evaluate', 'publish']:
            self.assertTrue(self.job_runs(job, context, statuses))
        context['needs.resume.outputs.has_work'] = 'false'
        self.assertFalse(self.job_runs('resume_crawl', context, statuses))
        self.assertTrue(self.job_runs('evaluate', context, statuses))
        for failed in ['failure', 'cancelled']:
            statuses['resume'] = failed
            self.assertFalse(self.job_runs('evaluate', context, statuses))
        statuses['evaluate'] = 'failure'
        self.assertFalse(self.job_runs('publish', context, statuses))

    def test_scheduled_run_evaluates_after_failed_shard_and_still_publishes(self):
        context = {'github.ref': 'refs/heads/main', 'github.run_attempt': 1, 'inputs.resume_run': '',
                   'needs.frame.outputs.dry_run': 'false'}
        statuses = {'frame': 'success', 'crawl': 'failure', 'resume': 'skipped', 'resume_crawl': 'skipped', 'evaluate': 'success'}
        for job in ['frame', 'crawl', 'evaluate', 'publish']:
            self.assertTrue(self.job_runs(job, context, statuses))
        self.assertFalse(self.job_runs('resume', context, statuses))
        self.assertFalse(self.job_runs('resume_crawl', context, statuses))
        self.assertEqual(self.workflow['on']['schedule'][0]['cron'], '17 2 * * 1')

    def test_cross_run_downloads_are_authenticated_and_evaluation_uses_current_artifacts(self):
        config = self.workflow['jobs']['resume']
        self.assertEqual(config['permissions']['actions'], 'read')
        downloads = [step['with'] for step in config['steps'] if step.get('uses', '').startswith('actions/download-artifact@')]
        self.assertEqual(len(downloads), 2)
        for source in downloads:
            self.assertIn('inputs.resume_run', source['run-id'])
            self.assertEqual(source['github-token'], '${{ github.token }}')
        for step in self.workflow['jobs']['evaluate']['steps']:
            if step.get('uses', '').startswith('actions/download-artifact@'):
                if step['if'] == "inputs.evaluate_run == ''":
                    self.assertNotIn('run-id', step['with'])
                else:
                    self.assertEqual(step['if'], "inputs.evaluate_run != ''")
                    self.assertEqual(step['with']['run-id'], '${{ inputs.evaluate_run }}')
                    self.assertEqual(step['with']['github-token'], '${{ github.token }}')
        for job in ['crawl', 'resume_crawl']:
            seal = next(s for s in self.workflow['jobs'][job]['steps'] if 'refresh/seal.mjs' in s.get('run', ''))
            self.assertEqual(seal['if'], 'always()')

    def test_evaluation_recovery_skips_all_collection_and_waits_for_verified_outputs(self):
        context = {'github.ref': 'refs/heads/main', 'github.run_attempt': 1,
                   'inputs.evaluate_run': '43639821973', 'inputs.resume_run': ''}
        statuses = {'frame': 'skipped', 'crawl': 'skipped', 'resume': 'skipped',
                    'resume_crawl': 'skipped', 'evaluate': 'success'}
        for job in ['frame', 'crawl', 'resume', 'resume_crawl', 'publish']:
            self.assertFalse(self.job_runs(job, context, statuses))
        self.assertTrue(self.job_runs('evaluate', context, statuses))
        context['needs.evaluate.outputs.dry_run'] = 'false'
        self.assertTrue(self.job_runs('publish', context, statuses))
        statuses['evaluate'] = 'failure'
        self.assertFalse(self.job_runs('publish', context, statuses))
        for extra in [{'github.run_attempt': 2}, {'github.ref': 'refs/heads/other'},
                      {'inputs.resume_run': '123'}]:
            self.assertFalse(self.job_runs('evaluate', {**context, **extra}, statuses))
        self.assertEqual(self.workflow['jobs']['evaluate']['outputs']['dry_run'], '${{ steps.recover.outputs.dry_run }}')

    def test_actual_npm_retry_scripts_stop_on_success_and_after_three_failures(self):
        scripts = [step['run'] for job in ['crawl', 'resume_crawl', 'evaluate'] for step in self.workflow['jobs'][job]['steps']
                   if 'npm ci ' in step.get('run', '')]
        self.assertEqual(len(scripts), 6)
        for script in scripts:
            for succeed_on in (1, 3, 4):
                # Shell functions are the only npm/sleep implementations; nothing installs or connects.
                fake = ('calls=0\nnpm() { calls=$((calls + 1)); test "$calls" -ge ' + str(succeed_on) + '; }\n'
                        'sleep() { :; }\ntrap \'echo "$calls"\' EXIT\n')
                result = subprocess.run(['bash'], input=fake + script, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0 if succeed_on <= 3 else 1)
                self.assertEqual(result.stdout.strip(), str(min(succeed_on, 3)))

    def test_retry_only_follows_the_first_failed_bot_dispatch(self):
        self.workflow = yaml.load((ROOT / '.github/workflows/retry-refresh-ci.yml').read_text(), Loader=yaml.BaseLoader)
        ci_name = yaml.load((ROOT / '.github/workflows/cookieguard-ci.yml').read_text(), Loader=yaml.BaseLoader)['name']
        self.assertEqual(self.workflow['on'], {'workflow_run': {
            'workflows': [ci_name], 'branches': ['refresh/data/*'], 'types': ['completed']}})
        self.assertEqual(self.workflow['permissions'], {'actions': 'write', 'pull-requests': 'read'})
        context = {'github.run_attempt': 1, 'github.repository': 'fixture/repo',
                   'github.event.workflow_run.head_repository.full_name': 'fixture/repo',
                   'github.event.workflow_run.actor.login': 'github-actions[bot]',
                   'github.event.workflow_run.event': 'workflow_dispatch',
                   'github.event.workflow_run.run_attempt': 1, 'github.event.workflow_run.conclusion': 'failure'}
        self.assertTrue(self.job_runs('retry', context, {}))
        for field, value in [('run_attempt', 2), ('event', 'pull_request'), ('actor.login', 'maintainer'),
                             ('head_repository.full_name', 'fork/repo'), ('conclusion', 'action_required'),
                             ('conclusion', 'cancelled'), ('conclusion', 'success')]:
            with self.subTest(field=field, value=value):
                self.assertFalse(self.job_runs('retry', {**context, 'github.event.workflow_run.' + field: value}, {}))
        self.assertFalse(self.job_runs('retry', {**context, 'github.run_attempt': 2}, {}))

    def test_dispatch_reports_only_observed_results_for_the_exact_pr_commit(self):
        workflow = yaml.load((ROOT / '.github/workflows/cookieguard-ci.yml').read_text(), Loader=yaml.BaseLoader)
        report = workflow['jobs']['report-dispatch']
        self.assertEqual(report['needs'], ['toolkit', 'browser-use'])
        self.assertEqual(report['permissions'], {'actions': 'read', 'pull-requests': 'read', 'statuses': 'write'})
        self.assertEqual(len(report['steps']), 1)
        browser = workflow['jobs']['browser-use']
        names = [workflow['jobs']['toolkit']['name']] + [
            browser['name'].replace('${{ matrix.python }}', v) for v in browser['strategy']['matrix']['python']]
        head = {'repo': {'full_name': 'fixture/repo'}, 'ref': 'refresh/data/2026-12-14', 'sha': 'a' * 40}
        pr = {'state': 'open', 'base': {'ref': 'main'}, 'head': head}
        jobs = [{'name': name, 'status': 'completed', 'conclusion': 'success', 'head_sha': head['sha'],
                 'run_id': 123, 'html_url': 'https://example.invalid/jobs/' + str(i)} for i, name in enumerate(names, 1)]
        env = {'GITHUB_REPOSITORY': 'fixture/repo', 'GITHUB_SHA': head['sha'], 'GITHUB_REF_NAME': head['ref'],
               'GITHUB_RUN_ID': '123', 'REPORT_PR': '77'}
        def execute(current, results, fails=False):
            statuses = []
            def gh(args):
                self.assertEqual(args[:2], ['gh', 'api'])
                if args[2] == 'repos/fixture/repo/pulls/77':
                    return json.dumps(current)
                if args[2] == 'repos/fixture/repo/actions/runs/123/jobs?filter=latest&per_page=100':
                    return json.dumps({'jobs': results})
                self.assertEqual(args[2:5], ['repos/fixture/repo/statuses/' + head['sha'], '--method', 'POST'])
                statuses.append(dict(arg.split('=', 1) for arg in args[6::2]))
                return '{}'
            with patch.dict(os.environ, env, clear=True), patch('subprocess.check_output', side_effect=gh):
                with self.assertRaises(SystemExit) if fails else contextlib.nullcontext():
                    exec(report['steps'][0]['run'], {})
            return statuses
        posted = execute(pr, jobs)
        self.assertEqual([(s['context'], s['target_url'], s['state']) for s in posted],
                         [(j['name'], j['html_url'], 'success') for j in jobs])
        for outcome in ['failure', 'skipped', 'timed_out', 'neutral']:
            posted = execute(pr, [{**jobs[0], 'conclusion': outcome}, *jobs[1:]], fails=True)
            self.assertEqual([s['state'] for s in posted], ['failure', 'success', 'success', 'success'])
        for change in [{'state': 'closed'}, {'base': {'ref': 'other'}}, {'head': {**head, 'sha': 'b' * 40}},
                       {'head': {**head, 'repo': {'full_name': 'fork/repo'}}}, {'head': {**head, 'ref': 'other'}}]:
            self.assertEqual(execute({**pr, **change}, jobs, fails=True), [])
        for results in [jobs[:-1], jobs + [jobs[0]], *[[{**jobs[0], **change}, *jobs[1:]] for change in
                        [{'run_id': 456}, {'head_sha': 'b' * 40}, {'status': 'in_progress'}]]]:
            self.assertEqual(execute(pr, results, fails=True), [])

    def test_retry_script_rechecks_the_run_and_current_pr_before_rerunning_failed_jobs(self):
        workflow = yaml.load((ROOT / '.github/workflows/retry-refresh-ci.yml').read_text(), Loader=yaml.BaseLoader)
        steps = workflow['jobs']['retry']['steps']
        self.assertEqual(len(steps), 1)
        branch = 'refresh/data/2026-12-14'
        run = {'path': '.github/workflows/cookieguard-ci.yml', 'head_branch': branch, 'head_sha': 'a' * 40,
               'status': 'completed', 'conclusion': 'failure', 'run_attempt': 1}
        bot = {'login': 'github-actions[bot]'}
        pr = {'draft': False, 'user': bot, 'auto_merge': {'enabled_by': bot}, 'labels': [{'name': 'auto-merge'}],
              'head': {'repo': {'full_name': 'fixture/repo'}, 'ref': branch, 'sha': run['head_sha']}}
        # Execute the workflow shell with a closed set of in-memory GitHub responses.
        fake = """
        gh() {
          case "$*" in
            "api repos/fixture/repo/actions/runs/123") echo "$RUN_JSON" ;;
            "api --method GET repos/fixture/repo/pulls -f state=open -f base=main -f head=fixture:refresh/data/2026-12-14") echo "$PRS_JSON" ;;
            "api --method POST repos/fixture/repo/actions/runs/123/rerun-failed-jobs") echo RETRY ;;
            *) exit 99 ;;
          esac
        }
        """
        def retries(current, prs):
            env = {'PATH': os.environ['PATH'], 'GITHUB_REPOSITORY': 'fixture/repo', 'GITHUB_REPOSITORY_OWNER': 'fixture',
                   'RUN_ID': '123', 'RUN_JSON': json.dumps(current), 'PRS_JSON': json.dumps(prs)}
            result = subprocess.run(['bash'], input=fake + steps[0]['run'], env=env, check=True, capture_output=True, text=True)
            return result.stdout.splitlines().count('RETRY')
        self.assertEqual(retries(run, [pr]), 1)
        self.assertEqual(retries({**run, 'conclusion': 'timed_out'}, [pr]), 1)
        for change in [{'run_attempt': 2}, {'status': 'in_progress'}, {'conclusion': 'success'},
                       {'path': '.github/workflows/monthly-refresh.yml'}, {'head_branch': 'refresh/model/2026-12-14'}]:
            self.assertEqual(retries({**run, **change}, [pr]), 0)
        self.assertEqual(retries(run, []), 0)
        for change in [{'draft': True}, {'auto_merge': None}, {'labels': []}, {'user': {'login': 'someone'}},
                       {'head': {**pr['head'], 'sha': 'b' * 40}}, {'head': {**pr['head'], 'repo': {'full_name': 'fork/repo'}}}]:
            self.assertEqual(retries(run, [{**pr, **change}]), 0)

if __name__ == '__main__':
    unittest.main()
