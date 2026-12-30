"""Fase 2 — Testar: registro dos experimentos e seção do painel por experimento/variante."""
import unittest
from datetime import datetime, timezone

from ei.producao import metricas as M

AGORA = datetime(2026, 12, 27, 16, 45, tzinfo=timezone.utc)

EXPERIMENTOS = [
    {'id': 'E1', 'nome': 'Duração 50s vs. 86s', 'status': 'planejado', 'amostra_minima': 12,
     'metrica_primaria': 'share+save/1.000 Views',
     'variantes': [{'id': '50s', 'amostra_minima': 6}, {'id': '86s', 'amostra_minima': 6}]},
    {'id': 'E3', 'nome': 'CTA/loop', 'status': 'preparado', 'amostra_minima': 8,
     'metrica_primaria': 'follows/1.000 Views',
     'variantes': [{'id': 'cta-serie-meio', 'amostra_minima': 8},
                   {'id': 'base-atual', 'amostra_minima': None}]},
    {'id': 'E4', 'nome': 'Fórmulas intercaladas', 'status': 'em_coleta', 'amostra_minima': 12,
     'metrica_primaria': 'share+save/1.000 Views por fórmula',
     'variantes': [{'id': 'F5', 'amostra_minima': 3}, {'id': 'F3', 'amostra_minima': None}]},
]


def obs(views, shares, saves, follows, comments, skip, watch):
    return {'views': views, 'shares': shares, 'saves': saves, 'follows': follows,
            'comments': comments, 'reels_skip_rate_pct': skip, 'average_watch_time_s': watch,
            'idade_h': 30.0, 'duracao_s': 85}


def registro():
    return {'plataformas': {
        'ei-100-a': {'instagram': {'experimento': 'E1', 'variante': '50s',
                                   'observacoes': [obs(1000, 4, 2, 1, 1, 10.0, 30.0)]}},
        'ei-101-b': {'instagram': {'experimento': 'E1', 'variante': '50s',
                                   'observacoes': [obs(2000, 2, 2, 0, 0, 20.0, 25.0)]}},
        'ei-102-c': {'instagram': {'experimento': 'E1', 'variante': '86s',
                                   'observacoes': [obs(1000, 1, 0, 0, 0, 25.0, 32.0)]}},
        # dois experimentos ortogonais no mesmo post (E4 fórmula x E3 CTA)
        'ei-103-d': {'instagram': {'experimentos': [{'experimento': 'E4', 'variante': 'F5'},
                                                    {'experimento': 'E3', 'variante': 'cta-serie-meio'}],
                                   'observacoes': [obs(1000, 3, 1, 2, 2, 15.0, 28.0)]}},
        # etiquetado, ainda sem observação: conta na amostra, taxas indisponíveis
        'ei-104-e': {'instagram': {'experimento': 'E4', 'variante': 'F3'}},
        # métrica ausente não vira zero
        'ei-105-f': {'instagram': {'experimento': 'E3', 'variante': 'base-atual',
                                   'observacoes': [obs(1500, None, 1, None, 1, None, None)]}},
    }}


class TestPainelExperimentos(unittest.TestCase):
    def painel(self, reg):
        return M.painel(reg, {}, AGORA, EXPERIMENTOS)

    def test_agrupamento_por_variante_com_mediana(self):
        texto = self.painel(registro())
        self.assertIn('## Experimentos', texto)
        # E1/50s: share+save/1k por post = 6,0 e 2,0 -> mediana 4; skip 10/20 -> 15%
        self.assertIn('| 50s | 2/6 | 3000 | 4 |', texto)
        self.assertIn('15%', texto)
        self.assertIn('| 86s | 1/6 | 1000 | 1 |', texto)
        self.assertIn('amostra parcial (3/12) — não concluir', texto)

    def test_dois_experimentos_ortogonais_no_mesmo_post(self):
        texto = self.painel(registro())
        self.assertIn('| F5 | 1/3 | 1000 | 4 | 2 | 2 | 15% | 28 s |', texto)       # E4
        self.assertIn('| cta-serie-meio | 1/8 | 1000 | 4 | 2 | 2 | 15% | 28 s |', texto)  # E3

    def test_variante_de_observacao_nao_fecha_amostra_e_sem_obs_vira_traco(self):
        texto = self.painel(registro())
        self.assertIn('| F3 | 1/– | – | – | – | – | – | – |', texto)
        # E4: só o F5 conta para a amostra (1/12), o F3 de observação não
        self.assertIn('amostra parcial (1/12) — não concluir', texto)

    def test_metrica_ausente_nao_vira_zero(self):
        texto = self.painel(registro())
        # base-atual: shares/follows/skip/watch ausentes -> –, comments 1/1500 -> 0.7
        self.assertIn('| base-atual | 1/– | 1500 | – | – | 0.7 | – | – |', texto)
        # e a base não conta para a amostra do E3 (só o cta-serie-meio: 1/8)
        self.assertIn('amostra parcial (1/8) — não concluir', texto)

    def test_sem_etiqueta_aguardando_amostra(self):
        texto = self.painel({'plataformas': {}})
        for trecho in ('aguardando amostra (0/12)', 'aguardando amostra (0/8)'):
            self.assertIn(trecho, texto)
        self.assertNotIn('amostra parcial', texto)

    def test_etiqueta_desconhecida_aparece(self):
        reg = {'plataformas': {'ei-999-x': {'instagram': {'experimento': 'E9', 'variante': 'z',
                                                          'observacoes': [obs(10, 0, 0, 0, 0, 1.0, 1.0)]}}}}
        texto = self.painel(reg)
        self.assertIn('E9 — (sem registro em dados/experimentos.json)', texto)
        self.assertIn('ei-999-x', texto)


class TestRegistroExperimentos(unittest.TestCase):
    def test_experimentos_com_schema_e_amostra_coerente(self):
        exps = M.ler_experimentos()
        ids = [e['id'] for e in exps]
        self.assertEqual(ids[:7], ['E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7'])  # E7 = intercalação lote 5 (29/12/2026)
        self.assertEqual(len(ids), len(set(ids)))  # experimento novo (E9) entra sem renumerar
        for e in exps:
            for campo in ('nome', 'hipotese', 'desenho', 'metrica_primaria', 'amostra_minima',
                          'criterio_decisao', 'janela', 'status', 'variantes', 'posts'):
                self.assertIn(campo, e, f"{e['id']} sem {campo}")
            self.assertIn(e['status'], ('planejado', 'preparado', 'em_coleta', 'concluido', 'pausado'))
            # posts etiquetados podem existir (coleta começou em
            # 27/12/2026); cada um aponta variante declarada
            self.assertIsInstance(e['posts'], list)
            for post in e['posts']:
                self.assertIn(post['variante'],
                              [v['id'] for v in e['variantes']], e['id'])
            soma = sum(v['amostra_minima'] for v in e['variantes'] if v['amostra_minima'] is not None)
            self.assertEqual(soma, e['amostra_minima'], e['id'])

    def test_painel_real_sem_etiquetas_aguarda_amostra(self):
        texto = M.painel({'plataformas': {}}, {}, AGORA)   # lê dados/experimentos.json do disco
        for n in (12, 8, 6, 4):
            self.assertIn(f'aguardando amostra (0/{n})', texto)


if __name__ == '__main__':
    unittest.main()
