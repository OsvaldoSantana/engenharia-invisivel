"""Fase 1 — Medir: parse do Insights, D+1/D+7, painel por taxas e estado do aprendizado."""
import io
import json
import unittest
from datetime import datetime, timezone

from ei.producao import aprendizado as A, metricas as M

RESPOSTA = {
    'media': {'published_at': '2026-12-26T14:53:50-08:00', 'duration': '1m 25s'},
    'metrics': [
        {'id': 'views', 'official_name': True, 'value': 1501},
        {'id': 'likes', 'official_name': True, 'value': 43},
        {'id': 'comments', 'official_name': True, 'value': 1},
        {'id': 'shares', 'official_name': True, 'value': 1},
        {'id': 'saves', 'official_name': True, 'value': 1},
        {'id': 'follows', 'official_name': True, 'value': 1},
        {'id': 'avg_watch_time', 'official_name': True, 'value': '32s'},
        {'id': 'skip_rate', 'official_name': True, 'value': '21.4%'},
        {'id': 'engagement_rate', 'official_name': False, 'status': 'No data yet.'},
        {'id': 'audience_retention', 'official_name': True, 'status': 'Not available.'},
    ],
}
AGORA = datetime(2026, 12, 27, 16, 45, tzinfo=timezone.utc)   # 13h45 BRT, ~17,9 h após publicar


def registro():
    return {'plataformas': {'ei-003-ciclovia-tim-maia': {'instagram': {
        'id': '18448456093196191', 'publicado_em': '2026-12-26',
        'views_d1': None, 'views_d7': None, 'observacoes_views': []}}}}


class TestObservacao(unittest.TestCase):
    def test_parse_e_ausente_vira_none(self):
        o = M.observacao(RESPOSTA, AGORA)
        self.assertEqual((o['views'], o['likes'], o['follows']), (1501, 43, 1))
        self.assertEqual((o['average_watch_time_s'], o['reels_skip_rate_pct']), (32.0, 21.4))
        self.assertEqual(o['duracao_s'], 85)
        self.assertEqual(o['publicado_em'], '2026-12-26T19:53:50-03:00')
        self.assertIsNone(o['viewers'])            # ausente não vira zero
        self.assertNotIn('engagement_rate', o)     # métrica não oficial fora

    def test_d1_so_fecha_depois_de_24h(self):
        reg = registro()
        M.aplicar(reg, 'ei-003-ciclovia-tim-maia', M.observacao(RESPOSTA, AGORA))
        ig = reg['plataformas']['ei-003-ciclovia-tim-maia']['instagram']
        self.assertEqual(ig['publicado_em'], '2026-12-26T19:53:50-03:00')  # hora exata substitui a data
        self.assertIsNone(ig['views_d1'])          # 17,9 h: ainda não é D+1
        depois = datetime(2026, 12, 28, 0, 0, tzinfo=timezone.utc)          # ~28 h
        r2 = json.loads(json.dumps(RESPOSTA)); r2['metrics'][0]['value'] = 1600
        M.aplicar(reg, 'ei-003-ciclovia-tim-maia', M.observacao(r2, depois))
        self.assertEqual(ig['views_d1'], 1600)
        self.assertIsNone(ig['views_d7'])
        self.assertEqual(len(ig['observacoes']), 2)


class TestPainel(unittest.TestCase):
    def test_taxas_por_mil_e_amostra_pequena(self):
        reg = registro()
        M.aplicar(reg, 'ei-003-ciclovia-tim-maia', M.observacao(RESPOSTA, AGORA))
        roteiros = {'ei-003-ciclovia-tim-maia': {'formula': 'F1', 'cenas': [{'fala': 'Como uma onda?'}]}}
        texto = M.painel(reg, roteiros, AGORA)
        self.assertIn('28.6', texto)               # 43 likes / 1501 views * 1000
        self.assertIn('F1', texto)
        self.assertIn('Como uma onda?', texto)
        self.assertIn('não dá para concluir', texto)


class TestAprendizadoPublico(unittest.TestCase):
    def test_oembed_sem_credencial(self):
        corpo = json.dumps({'title': 'T', 'author_name': 'Engenharia Invisível',
                            'author_url': 'https://www.youtube.com/@EngenhariaInvisivelRaioX'}).encode()
        d = A.publico('QJ-M1BNccgE', abrir=lambda u, timeout: io.BytesIO(corpo))
        self.assertEqual(d['autor'], 'Engenharia Invisível')

        def falha(u, timeout):
            raise OSError('404')
        self.assertIsNone(A.publico('inexistente', abrir=falha))

    def test_estado_sem_expor_segredo(self):
        e = A.estado(cfg={'metricas_publicas': False, 'publicacao': {'ligada': False}}, env={})
        self.assertEqual(e, {'metricas_publicas': False, 'credencial_yt_configurada': False,
                             'publicacao_ligada': False})


if __name__ == '__main__':
    unittest.main()
