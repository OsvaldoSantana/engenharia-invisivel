"""Formato obra (docs/FORMATO_OBRA.md): portão de trama, cenas novas e sinal de tempo no painel."""
import copy
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))
from ei.producao import estoque, fatos, metricas as M, publicacao as P, trama as T  # noqa: E402
from ei.producao.roteiro import RoteiroInvalido, carregar  # noqa: E402

OBRAS = sorted(p for p in (RAIZ / 'roteiros').glob('ei-*.json') if json.loads(p.read_text('utf-8')).get('formato') == 'obra')


class TestTrama(unittest.TestCase):
    def test_obras_passam_em_tudo(self):
        self.assertGreaterEqual(len(OBRAS), 2)
        for p in OBRAS:
            r = carregar(p); self.assertEqual(T.validar(r), []); self.assertEqual(fatos.conferir(r, 85), [], r['id'])

    def test_quem_nao_declara_fica_de_fora(self):
        self.assertEqual(T.validar({'id': 'ei-001-x', 'cenas': []}), [])

    def test_reprova_o_molde_antigo(self):
        def fala(i, s):
            return lambda r: r['cenas'][i].update(fala=s)
        casos = {
            'entrega cedo': fala(1, 'Spoiler: o segredo é a laje.'),
            'bordão': fala(3, 'Bora fazer a conta! Volta a fita.'),
            'duas viradas': lambda r: r['trama'].update(viradas=r['trama']['viradas'][:2]),
            'fora de ordem': lambda r: r['trama']['viradas'].reverse(),
            'conserto antes da falha': lambda r: r['trama']['viradas'][0].update(falha=4, conserto=2),
            'surpresa no meio': lambda r: r['trama'].update(surpresa=r['trama']['viradas'][-1]['conserto']),
            'índice fora': lambda r: r['trama'].update(surpresa=99),
            'índice booleano': lambda r: r['trama']['viradas'][0].update(falha=True),
            'demora a dar errado': lambda r: r['trama']['viradas'][0].update(falha=4, conserto=4 + 1),
            'sem convite': fala(-1, 'Toda obra esconde um truque, pode acreditar.'),
            'sem pergunta': fala(0, 'Hoje o assunto é garagem.'),
            'desenho repetido': lambda r: [c['visual'].update(modo='cavar') for c in r['cenas'][6:9]],
            'curto demais': lambda r: [c.update(fala='E aí vai.') for c in r['cenas'][6:-1]],
        }
        for nome, estraga in casos.items():
            r = copy.deepcopy(json.loads(OBRAS[0].read_text('utf-8'))); estraga(r)
            with self.subTest(nome), self.assertRaises(RoteiroInvalido):
                T.validar(r)

    def test_cada_modo_desenha_e_se_mexe(self):
        import cairocffi as cairo
        from ei.producao import H, W
        from ei.producao.cenas import CENAS
        def quadro(v, t):
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); CENAS[v['tipo']](cairo.Context(s), t, 3.0, v); s.flush(); return bytes(s.get_data())
        for p in OBRAS:
            vistos = {c['visual']['modo']: c['visual'] for c in json.loads(p.read_text('utf-8'))['cenas']}
            for m, v in vistos.items():
                self.assertNotEqual(quadro(v, .2), quadro(v, 1.1), f'{p.stem}/{m} parado')

    def test_portao_nao_entra_no_hash_do_estoque(self):
        self.assertIn('trama.py', estoque.FORA)


class TestFila(unittest.TestCase):
    def test_youtube_comeca_por_quem_rendeu_e_nada_some(self):
        fila, reg = P.ler(P.CONFIG)['fila'], P.ler(P.REGISTRO)
        for i in fila[:11]:
            self.assertGreaterEqual(max(o['views'] for o in reg['plataformas'][i]['instagram']['observacoes']), 600, i)
        self.assertEqual(len(fila), len(set(fila)))
        for p in OBRAS:
            self.assertIn(p.stem, fila)


class TestTempo(unittest.TestCase):
    def linhas(self, tempos, follows=0):
        t = datetime(2026, 12, 30, tzinfo=timezone.utc)
        return [{'episodio': f'e{k}', 'ig': {'publicado_em': (t + timedelta(hours=3 * k)).isoformat()},
                 'obs': {'views': 1000, 'idade_h': 24, 'average_watch_time_s': s, 'follows': follows}} for k, s in enumerate(tempos)]

    def test_para_a_fila_com_tres_seguidos(self):
        f = lambda *a: '\n'.join(M.secao_tempo(self.linhas(*a)))
        self.assertIn('PARE A FILA', f([30, 9, 12, 19.9])); self.assertNotIn('PARE', f([9, 12, 20])); self.assertNotIn('PARE', f([9, 12]))
        self.assertEqual(f([None, None]), '')

    def test_conta_o_caminho_ate_quinhentos(self):
        self.assertIn('1 por 1.000 Views. Neste ritmo, 500 seguidores pedem cerca de 0.5 milh', '\n'.join(M.secao_tempo(self.linhas([30, 30], 1))))


if __name__ == '__main__':
    unittest.main()
