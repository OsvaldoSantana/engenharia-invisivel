"""Condições que o parecer R02 do PR 89 exige na fala ou na tela. O portão de fatos confere números; isto confere as ressalvas."""
import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def roteiro(n):
    return json.loads(next((RAIZ / 'roteiros').glob(f'ei-0{n}-*.json')).read_text(encoding='utf-8'))


def mostra(c):
    return c['fala'] + ' | ' + ' '.join(str(x) for k, x in c['visual'].items() if k not in ('tipo', 'modo'))


class TestRessalvas(unittest.TestCase):
    EXIGE = {12: {6: r'setenta e cinco quilos', 7: r'[Nn]esse exemplo', 15: r'modelo ideal.*arranque, atrito.*SÓ DESEQUILÍBRIO', 17: r'outros dispositivos de segurança.*só técnico'},
             13: {4: r'lateral', 5: r'na lateral, o fundo é outra', 7: r'exemplo de pressão alta.*EXEMPLO DE PRESSÃO ALTA', 8: r'fundo inteiro.*\+200 kgf', 12: r'lembra.*SEM ESCALA', 13: r'SEM ESCALA', 17: r'nada de esquentar, furar ou congelar'},
             14: {8: r'exemplo, parado e com peso igual.*ÁREA APROXIMADA', 9: r'ÁREA APROXIMADA', 10: r'[Nn]essa conta', 12: r'pode marcar', 17: r'sondagem', 18: r'nesse exemplo'},
             15: {5: r'exemplo', 6: r'uso normal.*ALTURA ÷ 500 · VENTO DE SERVIÇO', 7: r'não é limite de segurança', 10: r'A meta é', 12: r'aceleração', 16: r'pistões.*energia', 17: r'engenheiro'}}
    PROIBE = {12: r'[Tt]rezentos, no pior caso', 13: r'[Nn]um dia quente|CASO QUENTE', 14: r'o chão não sente o peso', 15: r'sem trincar|firme|segur[ao]\b'}

    def test_ressalvas(self):
        for n, cs in self.EXIGE.items():
            r = roteiro(n)
            for k, rx in cs.items():
                with self.subTest(ep=n, cena=k):
                    self.assertRegex(mostra(r['cenas'][k]), rx)
            self.assertIsNone(re.search(self.PROIBE[n], ' '.join(map(mostra, r['cenas']))), n)
        self.assertNotRegex(roteiro(15)['descricao'], r'mais apertado'); self.assertIn('nem norma brasileira', roteiro(15)['descricao'])

    def test_movimento_ampliado_aparece_em_toda_cena_de_predio(self):
        try:
            from unittest import mock
            import cairocffi as cairo
            from ei.producao import H, W, cenas_balanco as B
        except (ImportError, OSError):
            self.skipTest('cairo não instalado')
        for k, c in enumerate(roteiro(15)['cenas']):
            v = c['visual']
            if v['tipo'] == 'balanco' and v['modo'] != 'cama':
                with self.subTest(cena=k), mock.patch.object(B, 'texto', wraps=B.texto) as t:
                    B.balanco(cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)), 1, 4, v)
                    self.assertEqual(sum('SEM ESCALA' in x.args[1] for x in t.call_args_list), 1)


if __name__ == '__main__':
    unittest.main()
