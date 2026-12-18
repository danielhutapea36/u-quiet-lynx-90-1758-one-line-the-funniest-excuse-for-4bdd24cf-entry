"""Unit tests for the funniest-excuse-for-being-late entry."""

import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import main

EXPECTED = "Sorry I'm late, my alarm clock quit this morning and left a resignation note on my pillow."


class TestLine(unittest.TestCase):
    def test_exact_content(self):
        self.assertEqual(main.LINE, EXPECTED)

    def test_char_count(self):
        self.assertEqual(len(main.LINE), 90)
        self.assertLessEqual(len(main.LINE), 150)
        self.assertGreaterEqual(len(main.LINE), 1)

    def test_word_count(self):
        self.assertEqual(len(main.LINE.split()), 17)
        self.assertLessEqual(len(main.LINE.split()), 20)

    def test_one_line(self):
        self.assertNotIn("\n", main.LINE)
        self.assertNotIn("\r", main.LINE)

    def test_one_sentence(self):
        self.assertTrue(main.LINE.endswith("."))
        self.assertEqual(main.LINE.count("."), 1)
        self.assertNotIn("!", main.LINE)
        self.assertNotIn("?", main.LINE)

    def test_gate_accepts_line(self):
        self.assertIsNone(main.validate(main.LINE))


class TestGateRejections(unittest.TestCase):
    def test_two_sentences(self):
        self.assertIsNotNone(main.validate("Sorry I'm late. My alarm quit."))

    def test_two_lines(self):
        self.assertIsNotNone(main.validate("Sorry I'm late.\nMy alarm quit."))

    def test_overlong(self):
        self.assertIsNotNone(main.validate("x" * 151 + "."))

    def test_empty(self):
        self.assertIsNotNone(main.validate(""))
        self.assertIsNotNone(main.validate("   "))

    def test_no_full_stop(self):
        self.assertIsNotNone(main.validate("Sorry I'm late"))

    def test_over_word_limit(self):
        self.assertIsNotNone(
            main.validate(" ".join(["word"] * 21) + ".")
        )

    def test_double_space_rejected(self):
        self.assertIsNotNone(main.validate("Sorry  I'm late."))

    def test_exclamation_rejected(self):
        self.assertIsNotNone(main.validate("Sorry I'm late!"))


class TestOutputPath(unittest.TestCase):
    def test_positional_arg(self):
        self.assertEqual(main.resolve_output_path(["main.py", "/tmp/a.txt"]), "/tmp/a.txt")

    def test_output_flag_separate(self):
        self.assertEqual(
            main.resolve_output_path(["main.py", "--output", "/tmp/b.txt"]),
            "/tmp/b.txt",
        )

    def test_output_flag_equals(self):
        self.assertEqual(
            main.resolve_output_path(["main.py", "--output=/tmp/c.txt"]),
            "/tmp/c.txt",
        )

    def test_env_var(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = os.environ.get("MAKEFUN_OUTPUT_DIR")
            os.environ["MAKEFUN_OUTPUT_DIR"] = tmp
            try:
                self.assertEqual(
                    main.resolve_output_path(["main.py"]),
                    os.path.join(tmp, "entry.txt"),
                )
            finally:
                if old is None:
                    del os.environ["MAKEFUN_OUTPUT_DIR"]
                else:
                    os.environ["MAKEFUN_OUTPUT_DIR"] = old

    def test_default(self):
        old = os.environ.pop("MAKEFUN_OUTPUT_DIR", None)
        try:
            self.assertEqual(main.resolve_output_path(["main.py"]), "/output/entry.txt")
        finally:
            if old is not None:
                os.environ["MAKEFUN_OUTPUT_DIR"] = old


class TestRun(unittest.TestCase):
    def test_run_writes_exact_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "entry.txt")
            result = subprocess.run(
                [sys.executable, "-P", "-s", "main.py", out],
                cwd=os.path.dirname(os.path.abspath(__file__)),
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(out, encoding="utf-8") as handle:
                self.assertEqual(handle.read(), EXPECTED + "\n")

    def test_determinism(self):
        with tempfile.TemporaryDirectory() as tmp:
            outs = []
            for name in ("one.txt", "two.txt"):
                out = os.path.join(tmp, name)
                subprocess.run(
                    [sys.executable, "-P", "-s", "main.py", out],
                    cwd=os.path.dirname(os.path.abspath(__file__)),
                    capture_output=True,
                    check=True,
                )
                with open(out, encoding="utf-8") as handle:
                    outs.append(handle.read())
            self.assertEqual(outs[0], outs[1])


if __name__ == "__main__":
    unittest.main()
