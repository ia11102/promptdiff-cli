import unittest

from promptdiff.core import diff_text, is_constraint, normalize_line, render_text


class NormalizeLineTest(unittest.TestCase):
    def test_collapses_whitespace_and_case(self):
        self.assertEqual(normalize_line('  Keep   Responses  '), 'keep responses')


class ConstraintDetectionTest(unittest.TestCase):
    def test_marker_is_detected(self):
        self.assertTrue(is_constraint('Do not mention pricing.'))

    def test_plain_prose_is_not_a_constraint(self):
        self.assertFalse(is_constraint('Use a neutral tone.'))

    def test_marker_matching_ignores_case(self):
        self.assertTrue(is_constraint('NEVER mention pricing.'))


class DiffTextTest(unittest.TestCase):
    def test_changed_line_is_paired(self):
        result = diff_text('Keep under 120 words.', 'Keep under 90 words.')
        self.assertEqual(result['entries'][0]['kind'], 'changed')
        self.assertEqual(result['counts']['changed'], 1)

    def test_removed_constraint_is_reported(self):
        result = diff_text('Do not mention pricing.', 'Mention pricing only when asked.')
        self.assertEqual(result['removed_constraints'], ['Do not mention pricing.'])

    def test_removed_constraint_survives_extra_spacing(self):
        result = diff_text('Do  not mention pricing.', 'Mention pricing only when asked.')
        self.assertEqual(result['removed_constraints'], ['Do  not mention pricing.'])

    def test_render_uses_stable_prefixes(self):
        result = diff_text('Alpha', 'Beta')
        rendered = render_text(result)
        self.assertIn('~ Alpha', rendered)
        self.assertIn('~ Beta', rendered)


if __name__ == '__main__':
    unittest.main()
