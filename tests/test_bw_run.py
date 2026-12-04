"""bw-run against stub bw, security and osascript: no vault, Keychain or dialog."""

import os
from pathlib import Path
import signal
import subprocess
import tempfile
import textwrap
import time
import unittest

BW_RUN = Path(__file__).parents[1] / 'skills/engineering/secrets/scripts/bw-run'

STUBS = {
    # Valid session is GOODKEY; unlock succeeds when the fd-3 password matches STUB_PW.
    'bw': r'''
        echo "bw $*" >> "$STUB/log"
        args=" $* "
        if [[ $args == *" status "* ]]; then echo "{\"status\":\"${STUB_STATUS:-locked}\"}"; exit 0; fi
        if [[ $args == *" unlock "* && $args == *"--check"* ]]; then [ "${BW_SESSION:-}" = GOODKEY ]; exit; fi
        if [[ $args == *" unlock "* ]]; then
          [ "$(head -n1 /dev/fd/3)" = "$STUB_PW" ] && { printf GOODKEY; exit 0; }
          echo "Invalid master password." >&2; exit 1
        fi
        [ "${BW_SESSION:-}" = GOODKEY ] && echo "RAN $*" || { echo locked >&2; exit 1; }
    ''',
    'security': r'''
        if [ "$1" = -i ]; then sed 's/.* -w //' > "$STUB/kc"; exit 0; fi
        [ -z "${STUB_KC_RC:-}" ] || exit "$STUB_KC_RC"
        [ -f "$STUB/kc" ] && cat "$STUB/kc" || exit 44
    ''',
    # `osascript -l JavaScript` is the Touch ID prompt; plain osascript is the password dialog.
    'osascript': r'''
        cat > /dev/null
        if [ "$1" = -l ]; then echo touchid >> "$STUB/log"; echo "${STUB_TOUCH:-UNAVAILABLE}"; exit 0; fi
        echo "dialog $3" >> "$STUB/log"; printf '%s\n' "$2" > "$STUB/msg"; sleep "${STUB_SLEEP:-0}"
        case "$STUB_PIN" in
          CANCEL) echo "User canceled. (-128)" >&2; exit 1 ;;
          TIMEOUT) echo TIMEOUT ;;
          *) echo "OK:$STUB_PIN" ;;
        esac
    ''',
}


class BwRunTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.stub = Path(temporary.name)
        bin_dir = self.stub / 'bin'
        bin_dir.mkdir()
        for name, body in STUBS.items():
            path = bin_dir / name
            path.write_text('#!/usr/bin/env bash\n' + textwrap.dedent(body))
            path.chmod(0o755)
        self.env = {**os.environ, 'PATH': f'{bin_dir}:{os.environ["PATH"]}', 'STUB': str(self.stub),
                    'TMPDIR': str(self.stub), 'STUB_PW': ' p%a ss+&', 'STUB_PIN': ' p%a ss+&'}

    def run_bw(self, *args, **env):
        return subprocess.run([str(BW_RUN), *args], env={**self.env, **env},
                              capture_output=True, text=True, timeout=30)

    def dialogs(self):
        log = self.stub / 'log'
        return log.read_text().count('dialog') if log.exists() else 0

    def test_unlocks_once_then_reuses_the_cached_session(self):
        first = self.run_bw('get', 'password', 'item')
        second = self.run_bw('get', 'password', 'item')
        self.assertEqual(first.stdout, 'RAN --nointeraction get password item\n')
        self.assertEqual(second.returncode, 0)
        self.assertEqual(self.dialogs(), 1)
        self.assertNotIn('GOODKEY', first.stdout + first.stderr + (self.stub / 'log').read_text())

    def touch_prompts(self):
        log = self.stub / 'log'
        return log.read_text().count('touchid') if log.exists() else 0

    def test_expired_working_key_renews_with_touch_id(self):
        (self.stub / 'kc').write_text('0:GOODKEY\n')
        self.assertEqual(self.run_bw('list', 'folders', STUB_TOUCH='OK').returncode, 0)
        self.assertEqual((self.touch_prompts(), self.dialogs()), (1, 0))
        expiry, key = (self.stub / 'kc').read_text().strip().split(':')
        self.assertEqual(key, 'GOODKEY')
        self.assertGreater(int(expiry), 0)

    def test_expired_key_falls_back_to_the_password_when_chosen_or_unusable(self):
        for touch in ('UNAVAILABLE', 'FAIL:-3', 'FAIL:-8', 'FAIL:-11'):
            with self.subTest(touch):
                (self.stub / 'log').unlink(missing_ok=True)
                (self.stub / 'kc').write_text('0:GOODKEY\n')
                self.assertEqual(self.run_bw('list', 'folders', STUB_TOUCH=touch).returncode, 0)
                self.assertEqual((self.touch_prompts(), self.dialogs()), (1, 1))

    def test_dead_key_skips_touch_id(self):
        (self.stub / 'kc').write_text('0:DEADKEY\n')
        self.assertEqual(self.run_bw('list', 'folders', STUB_TOUCH='OK').returncode, 0)
        self.assertEqual((self.touch_prompts(), self.dialogs()), (0, 1))

    def test_dialog_says_why_it_needs_the_password(self):
        cases = [
            (None, 'UNAVAILABLE', 'No saved session was found in Keychain.'),
            ('junk', 'UNAVAILABLE', 'The saved session in Keychain was unreadable.'),
            ('0:DEADKEY', 'OK', 'stopped working. A `bw lock`, `bw unlock` or `bw logout` run elsewhere ends it.'),
            ('0:GOODKEY', 'FAIL:-3', 'over 8 hours old. You chose to use the password instead of Touch ID.'),
            ('0:GOODKEY', 'UNAVAILABLE:-6', 'over 8 hours old. Touch ID and Apple Watch are not available'),
            ('0:GOODKEY', 'UNAVAILABLE:-8', 'over 8 hours old. Touch ID is locked out'),
        ]
        cases = [(*case, None) for case in cases] + [(None, 'UNAVAILABLE', 'Keychain would not give up', '51')]
        for cached, touch, reason, kc_rc in cases:
            with self.subTest(cached=cached, touch=touch):
                (self.stub / 'kc').unlink(missing_ok=True)
                if cached:
                    (self.stub / 'kc').write_text(cached + '\n')
                env = {'STUB_TOUCH': touch, **({'STUB_KC_RC': kc_rc} if kc_rc else {})}
                result = self.run_bw('list', 'folders', **env)
                # A Keychain that keeps refusing reads cannot finish the run either.
                self.assertEqual(result.returncode, 1 if kc_rc else 0)
                self.assertIn('Why: ', (self.stub / 'msg').read_text())
                self.assertIn(reason, (self.stub / 'msg').read_text())

    def test_parallel_runs_share_one_dialog(self):
        env = {**self.env, 'STUB_SLEEP': '2'}
        runs = [subprocess.Popen([str(BW_RUN), 'get', 'password', str(n)], env=env,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for n in range(3)]
        self.assertEqual([run.wait(timeout=30) for run in runs], [0, 0, 0])
        self.assertEqual(self.dialogs(), 1)

    def wait_for(self, check):
        deadline = time.monotonic() + 15
        while not check():
            self.assertLess(time.monotonic(), deadline, 'timed out waiting')
            time.sleep(0.1)

    def test_prompt_outlives_a_killed_caller(self):
        # An agent's helper or tool timeout kills the caller while the user is typing.
        run = subprocess.Popen([str(BW_RUN), 'get', 'password', 'item'], env={**self.env, 'STUB_SLEEP': '2'},
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        self.wait_for(lambda: self.dialogs() == 1)
        os.killpg(run.pid, signal.SIGKILL)
        run.wait(timeout=5)
        self.wait_for(lambda: (self.stub / 'kc').exists())
        self.assertEqual(self.run_bw('get', 'password', 'item').returncode, 0)
        self.assertEqual(self.dialogs(), 1)

    def test_a_short_timeout_still_gives_the_user_two_minutes(self):
        self.assertEqual(self.run_bw('get', 'password', 'item', BW_RUN_TIMEOUT='8').returncode, 0)
        self.assertIn('dialog 120\n', (self.stub / 'log').read_text())

    def test_zero_ttl_still_runs_the_unlocking_call(self):
        self.assertEqual(self.run_bw('get', 'password', 'item', BW_RUN_TTL='0').returncode, 0)

    def test_worker_that_never_reports_does_not_skip_renewal(self):
        perl = self.stub / 'bin' / 'perl'
        perl.write_text('#!/usr/bin/env bash\nexit 0\n')
        perl.chmod(0o755)
        (self.stub / 'kc').write_text('0:GOODKEY\n')
        result = self.run_bw('get', 'password', 'item')
        self.assertEqual(result.returncode, 1)
        self.assertIn('the unlock did not finish.', result.stderr)
        self.assertNotIn('RAN', result.stdout)

    def test_queued_worker_skips_the_prompt_once_its_caller_has_gone(self):
        for reaped in (True, False):
            with self.subTest(reaped=reaped):
                gone = subprocess.Popen(['true'])
                if reaped:
                    gone.wait()
                else:
                    self.addCleanup(gone.wait)
                    time.sleep(0.5)  # exited, not yet reaped: a zombie
                result = self.run_bw('get', 'password', 'item', BW_RUN_RESULT=str(self.stub / 'result'),
                                     BW_RUN_CALLER=str(gone.pid))
                self.assertEqual(result.returncode, 1)
                self.assertEqual(self.dialogs(), 0)

    def test_failures_name_the_cause(self):
        cases = {
            'the password dialog was cancelled.': {'STUB_PIN': 'CANCEL'},
            'the password dialog timed out.': {'STUB_PIN': 'TIMEOUT'},
            'no password entered.': {'STUB_PIN': ''},
            'bw unlock failed: Invalid master password.': {'STUB_PIN': 'wrong'},
            'signed out': {'STUB_STATUS': 'unauthenticated'},
        }
        touch_cases = {
            'the Touch ID prompt was cancelled.': {'STUB_TOUCH': 'FAIL:-2'},
            'the Touch ID prompt timed out.': {'STUB_TOUCH': 'TIMEOUT'},
            'the Touch ID prompt failed (FAIL:-4).': {'STUB_TOUCH': 'FAIL:-4'},
        }
        for message, env in {**cases, **touch_cases}.items():
            with self.subTest(message):
                (self.stub / 'kc').unlink(missing_ok=True)
                if message in touch_cases:
                    (self.stub / 'kc').write_text('0:GOODKEY\n')
                result = self.run_bw('get', 'password', 'item', **env)
                self.assertEqual(result.returncode, 1)
                self.assertIn(message, result.stderr)

    def test_refuses_commands_that_expose_or_end_the_session(self):
        for args in (['unlock', '--raw'], ['--quiet', 'logout'], ['serve'],
                     ['get', 'password', 'x', '--session=y']):
            with self.subTest(args):
                result = self.run_bw(*args)
                self.assertEqual(result.returncode, 2)
                self.assertTrue(result.stderr.startswith('bw-run: refusing'))
        self.assertEqual(self.dialogs(), 0)


if __name__ == '__main__':
    unittest.main()
