"""O registro precisa entrar na main mesmo se ela andou durante o render, numa máquina sem identidade do Git."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'gravar_dados.sh'


class TestGravarDados(unittest.TestCase):
    def test_main_andou_durante_o_render(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); limpo = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
            limpo.update(HOME=str(d), GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL='/dev/null',
                         GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='user.useConfigOnly', GIT_CONFIG_VALUE_0='true')

            def git(*a, em=d):
                return subprocess.run(['git', *a], cwd=em, env=limpo, check=True, capture_output=True, text=True).stdout
            eu = ('-c', 'user.name=t', '-c', 'user.email=t@t')
            git('init', '-q', '--bare', '-b', 'main', 'o.git'); git('clone', '-q', 'o.git', 'a')
            (d / 'a/x').write_text('1'); git('checkout', '-q', '-B', 'main', em=d / 'a'); git('add', '.', em=d / 'a')
            git(*eu, 'commit', '-qm', '1', em=d / 'a'); git('push', '-q', 'origin', 'main', em=d / 'a')
            git('clone', '-q', '--depth', '1', f'file://{d}/o.git', 'b')
            (d / 'a/x').write_text('2'); git(*eu, 'commit', '-qam', '2', em=d / 'a'); git('push', '-q', 'origin', 'main', em=d / 'a')
            (d / 'b/dados').mkdir(); (d / 'b/dados/r.json').write_text('{}')
            r = subprocess.run(['bash', str(SCRIPT), 'dados'], cwd=d / 'b', env=limpo, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('dados/r.json', git('ls-tree', '-r', '--name-only', 'main', em=d / 'o.git'))


if __name__ == '__main__':
    unittest.main()
