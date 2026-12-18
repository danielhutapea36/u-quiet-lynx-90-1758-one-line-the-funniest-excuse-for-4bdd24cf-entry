"""Tests for the one-line excuse entry.

Runs main.py as a subprocess and checks the exact output, the length,
the single-line/single-sentence shape, the validate() gate, the output
path handling, and determinism across two runs.
"""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "main.py")

EXPECTED = "Sorry I'm late, my alarm clock quit this morning and left a resignation note on my pillow."


def run_main(extra_args, env_extra=None):
    env = dict(os.environ)
    env.pop("MAKEFUN_OUTPUT_DIR", None)
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, MAIN, *extra_args],
        capture_output=True, text=True, env=env, check=False,
    )


class TestExcuseOutput(unittest.TestCase):
    def test_exact_output_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "entry.txt")
            result = run_main([out])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, EXPECTED + "\n")
            with open(out, encoding="utf-8") as handle:
                self.assertEqual(handle.read(), EXPECTED + "\n")

    def test_output_is_90_chars(self):
        self.assertEqual(len(EXPECTED), 90)

    def test_one_line(self):
        self.assertNotIn("\n", EXPECTED)
        self.assertNotIn("\r", EXPECTED)
        self.assertEqual(EXPECTED.count("\n"), 0)

    def test_one_sentence(self):
        self.assertEqual(EXPECTED.count("."), 1)
        self.assertTrue(EXPECTED.endswith("."))
        self.assertNotIn("!", EXPECTED)
        self.assertNotIn("?", EXPECTED)

    def test_output_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "flagged.txt")
            result = run_main(["--output", out])
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(out, encoding="utf-8") as handle:
                self.assertEqual(handle.read(), EXPECTED + "\n")

    def test_env_output_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_main([], env_extra={"MAKEFUN_OUTPUT_DIR": tmp})
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(os.path.join(tmp, "entry.txt"), encoding="utf-8") as handle:
                self.assertEqual(handle.read(), EXPECTED + "\n")

    def test_determinism_across_two_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = os.path.join(tmp, "a.txt")
            second = os.path.join(tmp, "b.txt")
            run_main([first])
            run_main([second])
            with open(first, encoding="utf-8") as handle:
                first_text = handle.read()
            with open(second, encoding="utf-8") as handle:
                second_text = handle.read()
            self.assertEqual(first_text, second_text)
            self.assertEqual(first_text, EXPECTED + "\n")


class TestValidateGate(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, HERE)
        import main as entry_main
        self.validate = entry_main.validate

    def tearDown(self):
        sys.path.pop(0)

    def test_gate_accepts_the_excuse(self):
        self.assertTrue(self.validate(EXPECTED))

    def test_gate_accepts_short_line(self):
        self.assertTrue(self.validate("Sorry I'm late."))

    def test_gate_rejects_empty(self):
        self.assertFalse(self.validate(""))

    def test_gate_rejects_whitespace_only(self):
        self.assertFalse(self.validate("   "))
        self.assertFalse(self.validate("\t\n"))

    def test_gate_rejects_over_140_chars(self):
        self.assertFalse(self.validate("x" * 141))
        self.assertFalse(self.validate("word " * 40))

    def test_gate_rejects_two_lines(self):
        self.assertFalse(self.validate("Sorry I'm late.\nMy alarm quit."))
        self.assertFalse(self.validate("line one\rline two"))

    def test_gate_rejects_non_string(self):
        self.assertFalse(self.validate(None))
        self.assertFalse(self.validate(42))


if __name__ == "__main__":
    unittest.main()
