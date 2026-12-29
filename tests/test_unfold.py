"""Runs the script against small repositories made for each test. Needs only Python and Git."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/unfold/scripts/unfold.py"


class Repository(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def git(self, *arguments):
        identity = ("-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false")
        subprocess.run(["git", *identity, *arguments], cwd=self.root, check=True, capture_output=True)

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def commit(self, message="change"):
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def run_script(self, *arguments, draft="", cwd="."):
        done = subprocess.run([sys.executable, str(SCRIPT), *arguments], cwd=self.root / cwd, input=draft.encode(), capture_output=True)
        return done.returncode, (done.stdout + done.stderr).decode()


class Changes(Repository):
    def setUp(self):
        super().setUp()
        self.git("init", "-q", "-b", "main")

    def test_work_before_the_first_commit(self):
        self.write("my file.py", "x = 1\n")
        self.assertIn("my file.py  (new, not in Git yet; +1 -0)", self.run_script("changes")[1])

    def test_every_kind_of_change(self):
        self.write("old.txt", "one\ntwo\nthree\nfour\nfive\nsix\n")
        self.write("gone.py", "x\n")
        self.write("café.py", "a\n")
        (self.root / "picture.bin").write_bytes(b"\0\1")
        self.commit()
        self.git("mv", "old.txt", "new.txt")
        self.write("new.txt", "one\ntwo\nthree\nfour\nfive\nSIX\n")
        self.write("café.py", "a\nb\n")
        (self.root / "picture.bin").write_bytes(b"\0\2")
        (self.root / "gone.py").unlink()
        self.commit()
        listed = self.run_script("changes", "HEAD")[1]
        self.assertIn("4 files", listed)
        self.assertIn("new.txt  (renamed; +1 -1; was old.txt; lines 6)", listed)
        self.assertIn("café.py  (changed; +1 -0; lines 2)", listed)
        self.assertIn("picture.bin  (changed; not text)", listed)
        self.assertIn("gone.py  (deleted; +0 -1)", listed)

    def test_the_first_commit_and_a_range(self):
        self.write("a.py", "a\n")
        self.commit()
        self.write("b.py", "b\n")
        self.commit()
        self.assertIn("a.py  (new; +1 -0)", self.run_script("changes", "HEAD~1")[1])
        self.assertIn("1 files", self.run_script("changes", "HEAD~1..HEAD")[1])

    def test_a_new_folder_with_many_files_is_one_line(self):
        self.write("a.py", "a\n")
        self.commit()
        for number in range(9):
            self.write(f"notes/{number}.md", "x\n")
        self.assertIn("notes/**  (new, not in Git yet; 9 files)", self.run_script("changes")[1])

    def test_nothing_to_explain(self):
        self.write("a.py", "a\n")
        self.commit("the last one")
        self.assertIn("the last one", self.run_script("changes")[1])

    def test_a_target_that_is_not_a_commit(self):
        for target in ("nope", "--output=x"):
            code, said = self.run_script("changes", "--", target)
            self.assertEqual(code, 2)
            self.assertIn(target, said)


class Check(Repository):
    def setUp(self):
        super().setUp()
        self.git("init", "-q", "-b", "main")
        self.write("src/cart.py", "\ndef total():\n    return 1\n")
        self.write("tests/a_test.py", "x\n")
        self.commit()

    def check(self, draft, cwd="."):
        return self.run_script("check", "HEAD", draft=draft, cwd=cwd)

    def test_a_good_draft(self):
        draft = "[`total()`](src/cart.py#L2), [cart.py:3](src/cart.py#L3), a [page](https://example.com/x.py#L99) and `tests/**`"
        self.assertEqual(self.check(draft), (0, "OK\n"))

    def test_links_are_relative_to_the_current_folder(self):
        self.assertEqual(self.check("[`total()`](cart.py#L2) and `a_test.py`", cwd="src"), (0, "OK\n"))

    def test_each_way_a_link_can_be_wrong(self):
        for link, reason in {
            "[`total()`](src/cart.py#L3)": "isn't on that line, but on 2",
            "[`sum()`](src/cart.py#L2)": "isn't in the file",
            "[cart.py:2](src/cart.py#L3)": "the text says line 2",
            "[here](src/cart.py#L9)": "it has 3 lines",
            "[here](src/cart.py#L1)": "that line is empty",
            "[here](src/shop.py)": "there is no such file here",
        }.items():
            with self.subTest(link):
                code, said = self.check(f"{link} `src/cart.py` `tests/**`")
                self.assertEqual(code, 1)
                self.assertIn(reason, said)

    def test_a_file_that_was_left_out(self):
        self.assertIn("tests/a_test.py: changed, but not in the explanation", self.check("`cart.py`")[1])

    def test_no_draft(self):
        self.assertEqual(self.check(" ")[0], 2)


class Examples(Repository):
    def test_the_links_in_the_examples_are_real(self):
        shop = self.root / "shop"
        subprocess.run([str(ROOT / "demo/make.sh"), str(shop)], check=True, capture_output=True)
        for name, commit in (("feature", "HEAD~1"), ("bug", "HEAD")):
            with self.subTest(name):
                draft = (ROOT / f"skills/unfold/examples/{name}.md").read_text(encoding="utf-8")
                self.assertEqual(self.run_script("check", commit, draft=draft, cwd="shop"), (0, "OK\n"))


if __name__ == "__main__":
    unittest.main()
