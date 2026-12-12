"""Coleta no Arquivo Sonoro da Câmara: leitura do roteiro de oradores e equilíbrio (sem rede)."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('arquivo_sonoro', ROOT / 'scripts' / 'voz' / 'arquivo_sonoro.py')
aso = importlib.util.module_from_spec(spec); spec.loader.exec_module(aso)

LINHA = '''<tr class="tr1"><td width="1%"><div align="center">
<input type="checkbox" id="checkboxTrecho" name="radio{n}" item-roteiro="{n}" horario="{h}" />
<input type="hidden" id="l{n}" value="{h}" /></td>
<td width="8%" class="TD"> 00:00:00 </td><td width="40%" class="TD">{nome}</td>
<td width="40%" class="TD">{q}</td><td width="20%"></td></tr>'''


def pagina(linhas):
    return ''.join(LINHA.format(n=i + 1, h=h, nome=n, q=q) for i, (h, n, q) in enumerate(linhas))


class TestArquivoSonoro(unittest.TestCase):
    def setUp(self):
        self.orig = aso._texto

    def tearDown(self):
        aso._texto = self.orig

    def test_trecho_vai_do_orador_ate_a_proxima_linha(self):
        aso._texto = lambda url: pagina([
            ('2026,9,1,15,8,16', 'Túlio Gadêlha', 'Deputado'),
            ('2026,9,1,15,13,24', 'Maria do Rosário', 'Deputada'),
            ('2026,9,1,15,13,43', 'Fulano de Tal', 'Deputado'),
            ('2026,9,1,15,14,0', 'Túlio Gadêlha', 'Deputado'),     # 17 s: curto demais
            ('2026,9,1,15,14,17', 'FIM', ''),
        ])
        t = aso.trechos_da_sessao(1, {aso.norm('Túlio Gadêlha'): 'Túlio Gadêlha'})
        self.assertEqual(len(t), 1)
        self.assertEqual((t[0]['ini'], t[0]['fim'], t[0]['dur_s']), ('2026,9,1,15,8,16', '2026,9,1,15,13,24', 308))

    def test_nome_normalizado_sem_acento(self):
        self.assertEqual(aso.norm('Túlio Gadêlha'), 'tulio gadelha')

    def test_equilibrio(self):
        itens = [{'deputado': 'A', 'dur_s': 300, 'cod': 1, 'ini': str(k)} for k in range(40)]
        itens += [{'deputado': n, 'dur_s': 300, 'cod': 1, 'ini': '0'} for n in 'BCDEFGHIJ' for _ in range(4)]
        out = aso.equilibrar(itens, .12)
        total = sum(i['dur_s'] for i in itens)
        self.assertLessEqual(sum(i['dur_s'] for i in out if i['deputado'] == 'A'), .12 * total)


if __name__ == '__main__':
    unittest.main()
