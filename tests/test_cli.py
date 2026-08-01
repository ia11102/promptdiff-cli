import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from promptdiff.cli import main


class CliTest(unittest.TestCase):
    def _write(self, directory, name, text):
        path = Path(directory) / name
        path.write_text(text, encoding='utf-8')
        return path

    def test_plain_output(self):
        with tempfile.TemporaryDirectory() as directory:
            old = self._write(directory, 'v1.md', 'You must answer in English.')
            new = self._write(directory, 'v2.md', 'You must answer in English.')
            output = io.StringIO()
            with redirect_stdout(output):
                code = main([str(old), str(new)])
        self.assertEqual(code, 0)
        self.assertIn('You must answer in English.', output.getvalue())

    def test_json_output(self):
        with tempfile.TemporaryDirectory() as directory:
            old = self._write(directory, 'v1.md', 'Do not mention pricing.')
            new = self._write(directory, 'v2.md', 'Mention pricing only when asked.')
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(['--json', str(old), str(new)])
        self.assertEqual(code, 0)
        payload = json.loads(output.getvalue())
        self.assertEqual(payload['removed_constraints'], ['Do not mention pricing.'])

    def test_removal_guard_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            old = self._write(directory, 'v1.md', 'Do not mention pricing.')
            new = self._write(directory, 'v2.md', 'Mention pricing only when asked.')
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(['--fail-on-removed-constraints', str(old), str(new)])
        self.assertEqual(code, 2)

    def test_missing_input_returns_one(self):
        output = io.StringIO()
        error = io.StringIO()
        with redirect_stdout(output), redirect_stderr(error):
            code = main(['missing-a.md', 'missing-b.md'])
        self.assertEqual(code, 1)
        self.assertIn('promptdiff:', error.getvalue())


if __name__ == '__main__':
    unittest.main()
