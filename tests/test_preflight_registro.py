import os
import subprocess
import tempfile
import unittest


class PreflightRegistroTest(unittest.TestCase):
    def _repo(self, tmp):
        def git(*args):
            subprocess.run(["git", *args], cwd=tmp, check=True,
                           capture_output=True,
                           env={**os.environ,
                                "GIT_AUTHOR_NAME": "t", "GIT_COMMITTER_NAME": "t",
                                "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_EMAIL": "t@t"})
        git("init", "-q", "-b", "main")
        open(os.path.join(tmp, "a.txt"), "w").write("a")
        git("add", "."); git("commit", "-qm", "init")
        git("clone", "-q", "--bare", tmp, tmp + "-origin.git")
        git("remote", "add", "origin", tmp + "-origin.git")
        git("fetch", "-q", "origin")
        return git

    def _run(self, tmp):
        script = os.path.join(os.path.dirname(__file__), "..",
                              "scripts", "preflight_registro.sh")
        return subprocess.run(["bash", os.path.abspath(script)], cwd=tmp,
                              capture_output=True, text=True)

    def test_main_limpa_sincronizada_passa(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._repo(tmp)
            r = self._run(tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("preflight ok", r.stdout)

    def test_branch_de_feature_falha(self):
        with tempfile.TemporaryDirectory() as tmp:
            git = self._repo(tmp)
            git("checkout", "-qb", "carisma/x")
            r = self._run(tmp)
            self.assertEqual(r.returncode, 1)
            self.assertIn("esperado 'main'", r.stderr)

    def test_arvore_suja_falha(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._repo(tmp)
            open(os.path.join(tmp, "a.txt"), "a").write("b")
            r = self._run(tmp)
            self.assertEqual(r.returncode, 1)
            self.assertIn("não commitadas", r.stderr)


if __name__ == "__main__":
    unittest.main()
