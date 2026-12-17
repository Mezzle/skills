"""Read saved evaluation artifacts without starting models."""
import hashlib
import json
from pathlib import Path

import pr_workflow

BRIEF = 'skills/engineering/review-loop/references/round-1-brief.md'
SECURITY = 'skills/in-progress/security-review/SKILL.md'
# Suite name -> where its runs are saved under the output directory.
SUITES = {'security-review': '.', 'pr-workflow': 'pr-workflow', 'review-loop': 'review-loop'}
RECORD = 'docs/experiments/evals.md'
RECORD_HEAD = ('# Eval runs\n\n'
               'One row per suite and provider, counting the latest attempt at each case, added by `./test results --record`. Raw artefacts stay\n'
               'in the gitignored `.eval-results/` on the host that ran them. A fingerprint is the\n'
               'first 12 characters of the SHA-256 of the instructions the suite fed the model.\n\n'
               '| Date | Suite | Provider | Model | Effort | Fingerprint | Passed | Status |\n'
               '| --- | --- | --- | --- | --- | --- | --- | --- |\n')


def fingerprint(suite, repo):
    """Hash of the instructions a suite feeds the model. Runners save it with each result."""
    if suite == 'pr-workflow':
        return hashlib.sha256(pr_workflow.instructions(repo / 'skills/engineering').encode()).hexdigest()
    return hashlib.sha256((repo / (BRIEF if suite == 'review-loop' else SECURITY)).read_bytes()).hexdigest()


def settings_key(result):
    return (result.get('provider', 'codex'), result.get('requested_model'),
            result.get('requested_effort'), result.get('claude_allow_unix_sockets'),
            result.get('skill_sha256'))


def saved_results(root, expected_cases, current_skill_hash, provider=None, history=False):
    records = []
    invalid = []
    for path in Path(root).glob('*/*/result.json'):
        try:
            result = json.loads(path.read_text())
            if (not isinstance(result, dict) or not isinstance(result.get('case'), str)
                    or type(result.get('passed')) is not bool
                    or type(result.get('repetition')) is not int or result['repetition'] < 1):
                raise ValueError('Malformed case result')
            if provider and result.get('provider', 'codex') != provider:
                continue
            if result.get('arm', 'current') != 'current':  # review-loop's baseline arm
                continue
            records.append({'result': result, 'path': str(path.resolve()),
                            'run': path.parent.parent.name, 'order': path.stat().st_mtime_ns})
        except (OSError, ValueError) as exc:
            invalid.append({'path': str(path), 'error': str(exc)})
    groups = []
    providers = sorted({record['result'].get('provider', 'codex') for record in records})
    for name in providers:
        available = [record for record in records if record['result'].get('provider', 'codex') == name]
        newest = max(available, key=lambda record: record['order'])
        key = settings_key(newest['result'])
        same_settings = [record for record in available if settings_key(record['result']) == key]
        cases = []
        for case in expected_cases:
            attempts = [record for record in same_settings if record['result']['case'] == case]
            if not attempts:
                cases.append({'case': case, 'status': 'NOT RUN', 'passed': 0, 'total': 0, 'sources': [], 'errors': []})
                continue
            latest = max(attempts, key=lambda record: record['order'])
            attempt = sorted([record for record in attempts if record['run'] == latest['run']],
                             key=lambda record: record['result']['repetition'])
            repetitions = [record['result']['repetition'] for record in attempt]
            planned = max(record['result'].get('planned_repetitions', max(repetitions)) for record in attempt)
            complete = repetitions == list(range(1, planned + 1))
            passed = sum(record['result']['passed'] for record in attempt)
            status = 'INCOMPLETE' if not complete else 'PASS' if passed == len(attempt) else 'FAIL'
            cases.append({'case': case, 'status': status, 'passed': passed, 'total': len(attempt),
                          'planned_repetitions': planned, 'sources': [record['path'] for record in attempt],
                          'errors': [error for record in attempt for error in record['result'].get('errors', [])]})
        stale = key[4] != current_skill_hash
        groups.append({'provider': name, 'model': key[1], 'effort': key[2], 'latest_run': newest['run'],
                       'claude_allow_unix_sockets': key[3], 'skill_sha256': key[4], 'stale': stale,
                       'status': 'PASS' if not stale and all(case['status'] == 'PASS' for case in cases) else 'INCOMPLETE OR FAIL',
                       'cases': cases})
    council = None
    council_paths = list(Path(root).glob('council-*/summary.json'))
    if council_paths and not provider:
        path = max(council_paths, key=lambda path: path.stat().st_mtime_ns)
        try:
            data = json.loads(path.read_text())
            council = {'status': 'PASS' if data.get('passed') is True else 'INCOMPLETE OR FAIL',
                       'blockers': [member['blocker'] for member in data.get('members', []) if member.get('blocker')],
                       'source': str(path.resolve())}
        except (OSError, ValueError, AttributeError) as exc:
            invalid.append({'path': str(path), 'error': str(exc)})
    report = {'providers': groups, 'council': council, 'invalid_artifacts': invalid}
    if history:
        report['history'] = [{'run': record['run'], 'provider': record['result'].get('provider', 'codex'),
                              'case': record['result']['case'], 'repetition': record['result']['repetition'],
                              'passed': record['result']['passed'], 'source': record['path']}
                             for record in sorted(records, key=lambda record: record['order'])]
    return report


def record_rows(suite, report):
    """One Markdown row per provider group that has run at least one case."""
    rows = []
    for group in report['providers']:
        total = sum(case['total'] for case in group['cases'])
        if not total:
            continue
        run = group['latest_run']
        date = f'{run[:4]}-{run[4:6]}-{run[6:8]}' if run[:8].isdigit() else run
        passed = sum(case['passed'] for case in group['cases'])
        rows.append(f"| {date} | {suite} | {group['provider']} | {group['model'] or 'default'} | "
                    f"{group['effort'] or 'default'} | `{(group['skill_sha256'] or 'unknown')[:12]}` | "
                    f"{passed}/{total} | {'STALE' if group['stale'] else group['status']} |")
    return rows


def record(repo, reports):
    """Append rows not already in the committed record. Returns the rows added."""
    path = repo / RECORD
    text = path.read_text() if path.exists() else RECORD_HEAD
    added = [row for suite, report in reports.items() for row in record_rows(suite, report) if row not in text]
    if added:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + '\n'.join(added) + '\n')
    return added


def show_results(args, repo):
    names = [args.suite] if getattr(args, 'suite', None) else list(SUITES)
    reports = {}
    for name in names:
        expected = [case['id'] for case in json.loads((repo / f'tests/cases/{name}.json').read_text())]
        reports[name] = saved_results(Path(args.output) / SUITES[name], expected, fingerprint(name, repo),
                                      args.provider, args.history)
    added = record(repo, reports) if getattr(args, 'record', False) else []
    if args.json:
        print(json.dumps({'suites': reports}, indent=2))
    else:
        print('Saved evals: latest settings per provider, latest attempt per case')
        for name, report in reports.items():
            print(f'\n== {name} ==')
            for group in report['providers']:
                print(f"{group['provider']} / {group['model'] or 'provider default'} / effort {group['effort'] or 'default'}")
                if group['provider'] == 'claude':
                    print(f"  Unix-socket filtering: {'disabled by opt-in' if group['claude_allow_unix_sockets'] else 'enabled'}")
                if group['stale']:
                    print('  STALE: instructions changed since these evaluations')
                for case in group['cases']:
                    print(f"  {case['status']:10} {case['case']:30} {case['passed']}/{case['total']}")
                    for error in case['errors']:
                        print(f'    {error}')
                print(f"  Overall: {group['status']}")
            if report['council']:
                print(f"Council: {report['council']['status']}")
                for blocker in report['council']['blockers']:
                    print(f'  {blocker}')
            for invalid in report['invalid_artifacts']:
                print(f"Invalid artifact: {invalid['path']}: {invalid['error']}")
            if args.history:
                print('Run history:')
                for item in report['history']:
                    print(f"  {item['run']} {item['provider']} {item['case']} #{item['repetition']} {'PASS' if item['passed'] else 'FAIL'}")
            if not report['providers'] and not report['council']:
                print('No saved evaluations')
        for row in added:
            print(f'\nRecorded in {RECORD}: {row}')
        print(f'\nArtifacts: {Path(args.output).resolve()}')

    def failing(report):
        return (not (report['providers'] or report['council'])
                or any(group['status'] != 'PASS' for group in report['providers'])
                or bool(report['council'] and report['council']['status'] != 'PASS')
                or bool(report['invalid_artifacts']))
    exists = any(report['providers'] or report['council'] for report in reports.values())
    return int(not exists or (args.check and any(failing(report) for report in reports.values())))
