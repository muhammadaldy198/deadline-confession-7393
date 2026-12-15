import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "main.py")
EXPECTED = "Missed the deadline, boss: the intern delegated it back to me, with notes."


def run_entry(path):
    env = dict(os.environ, ENTRY_OUTPUT=path)
    env.pop("MAKEFUN_OUTPUT_DIR", None)
    subprocess.run([sys.executable, "-P", "-s", MAIN], env=env, check=True,
                   capture_output=True, cwd="/")
    with open(path, "rb") as f:
        return f.read()


class EntryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def out(self, name="entry.txt"):
        return os.path.join(self.tmp.name, name)

    def test_exact_line(self):
        self.assertEqual(run_entry(self.out()), (EXPECTED + "\n").encode("utf-8"))

    def test_two_runs_byte_identical(self):
        self.assertEqual(run_entry(self.out("a.txt")), run_entry(self.out("b.txt")))

    def test_single_line(self):
        text = run_entry(self.out()).decode("utf-8")
        self.assertTrue(text.endswith("\n"))
        self.assertNotIn("\n", text[:-1])
        self.assertNotIn("\r", text)

    def test_length_1_to_280(self):
        line = run_entry(self.out()).decode("utf-8").rstrip("\n")
        self.assertGreaterEqual(len(line), 1)
        self.assertLessEqual(len(line), 280)

    def test_boss_and_deadline_anchor(self):
        line = run_entry(self.out()).decode("utf-8").lower()
        self.assertIn("boss", line)
        self.assertIn("deadline", line)

    def test_makefun_output_dir_fallback(self):
        out_dir = os.path.join(self.tmp.name, "nested", "out")
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out_dir)
        env.pop("ENTRY_OUTPUT", None)
        subprocess.run([sys.executable, MAIN], env=env, check=True, capture_output=True)
        with open(os.path.join(out_dir, "entry.txt"), encoding="utf-8") as f:
            self.assertEqual(f.read(), EXPECTED + "\n")


if __name__ == "__main__":
    unittest.main()
