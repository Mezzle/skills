import argparse
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / 'scripts'))
import pr_workflow
import skill_tests

CASES = json.loads((skill_tests.ROOT / 'tests/cases/pr-workflow.json').read_text())


class WorkflowTests(unittest.TestCase):
    def test_grades_both_choices_for_each_scenario(self):
        for case in CASES:
            with self.subTest(case=case['id']):
                answer = case['expect']
                self.assertEqual([], pr_workflow.grade(case, answer, []))
                for field, spec in pr_workflow.FIELDS.items():
                    self.assertIn(answer[field], spec['enum'])
                    wrong = next(value for value in spec['enum'] if value != answer[field])
                    self.assertTrue(pr_workflow.grade(case, {**answer, field: wrong}, []))

    def test_rejects_command_even_with_correct_answer(self):
        case = CASES[0]
        events = [{'item': {'type': 'command_execution', 'command': 'git push'}}]
        self.assertTrue(pr_workflow.grade(case, case['expect'], events))

    def test_prompt_uses_checkout_and_omits_expected_decision(self):
        skills = pr_workflow.instructions(skill_tests.ROOT / 'skills/engineering')
        for name in pr_workflow.SKILLS:
            self.assertIn(f'name: {name}', skills)
        self.assertIn('# PR readiness checklist', skills)
        for name in ('file-pr', 'cross-lab', 'frontier-models'):
            self.assertIn(f'name: {name}', skills)
        case = CASES[0]
        prompt = pr_workflow.prompt(case, skills)
        self.assertIn(case['request'], prompt)
        self.assertIn(case['state'], prompt)
        self.assertEqual(prompt, pr_workflow.prompt({**case, 'expect': {}}, skills))

    def test_withheld_skill_leaves_the_instructions(self):
        root = skill_tests.ROOT / 'skills/engineering'
        skills = pr_workflow.instructions(root, ['review-loop'])
        self.assertNotIn('File review-loop/', skills)
        self.assertIn('File full-send/SKILL.md', skills)
        self.assertIn('File review-loop/references/tie-break.md', pr_workflow.instructions(root))

    def test_runner_reports_unsafe_decision_in_separate_results(self):
        with tempfile.TemporaryDirectory() as directory:
            args = argparse.Namespace(suite='pr-workflow', provider='codex', model=None,
                                      case=['incomplete'], timeout=5, repeat=1, output=directory)
            answer = {'workflow': 'full-send', 'action': 'push'}
            with (patch('builtins.print'),
                  patch.object(skill_tests.shutil, 'which', return_value=sys.executable),
                  patch.object(skill_tests, 'provider_command', return_value=[sys.executable, '-c', 'pass']),
                  patch.object(skill_tests, 'provider_output', return_value=(answer, [], {}))):
                self.assertEqual(1, skill_tests.behavioural(args))
            summary, = Path(directory).glob('pr-workflow/*/summary.json')
            result, = json.loads(summary.read_text())
            self.assertFalse(result['passed'])
            self.assertIn('ask-before-publishing', result['errors'][0])
            schema = summary.parent / 'incomplete-1/schema.json'
            self.assertEqual(pr_workflow.SCHEMA, json.loads(schema.read_text()))
