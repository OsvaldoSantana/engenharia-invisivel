"""P0/P1: bloqueio não pode parecer publicação, e o estoque não depende do YouTube."""
import contextlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

try:
    from ei.producao import aprendizado as A, montagem as M, publicacao as P, youtube as Y
    TEM = True
except ImportError:
    TEM = False
try:
    from ei.producao import estoque as E
except ImportError:
    E = None
RAIZ = Path(__file__).resolve().parents[1]


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestEstado(unittest.TestCase):
    def planejar(self, com_oauth, **pub):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); cfg = json.loads(P.CONFIG.read_text(encoding='utf-8')); cfg['publicacao'].pop('bloqueio', None); cfg['publicacao'].update({'ligada': True, **pub})
            P.gravar(d / 'c.json', cfg); P.gravar(d / 'r.json', {'canal_id': 'C', 'videos': {}}); buf = io.StringIO()
            with mock.patch.multiple(P, CONFIG=d / 'c.json', REGISTRO=d / 'r.json'), mock.patch.object(
                    P.registro, 'transacao', lambda msg, muda: muda(mock.Mock(json=lambda p: P.ler(d / 'r.json')))), mock.patch.multiple(
                    Y, configurado=lambda *a: com_oauth, token=lambda: 't', conferir_canal=lambda *a, **k: {'id': 'C'},
                    videos_do_canal=lambda *a, **k: []), contextlib.redirect_stdout(buf):
                try:
                    P.main(['planejar']); codigo = 0
                except SystemExit as e:
                    codigo = e.code
            return codigo, buf.getvalue()

    def test_sem_oauth_e_bloqueado_e_fica_vermelho(self):
        codigo, log = self.planejar(False)
        self.assertNotIn(codigo, (0, None)); self.assertIn('estado=BLOQUEADO', log)

    def test_publicacao_nasce_bloqueada_no_repositorio(self):
        pub = P.ler(P.CONFIG)['publicacao']; self.assertFalse(P.ligada(pub)); self.assertFalse(P.ligada({**pub, 'ligada': True}))
        self.assertIn('estado=DESLIGADO', self.planejar(True, ligada=False)[1])

    def test_sem_homologacao_nao_e_escolhido(self):
        with mock.patch.object(P, 'HOMOLOGACOES', Path('/nao/existe')):
            codigo, log = self.planejar(True)
        self.assertEqual(codigo, 0); self.assertIn('estado=AGUARDA_HOMOLOGACAO', log); self.assertIn('\nid=\n', '\n' + log)

    def test_ei003_retido_espera_a_versao_corrigida(self):
        """O vídeo antigo fica retido, nada o reenvia, e a versão nova só entra com outro ID."""
        i = 'ei-003-ciclovia-tim-maia'; reg = P.ler(P.REGISTRO); velho = 'jguxt5T9418'; agora = datetime(2026, 12, 26, 13, tzinfo=timezone.utc)
        self.assertIn(velho, reg['retidos'])
        self.assertNotIn(velho, [e.get('video_id') for e in reg['videos'].values()])
        self.assertIsNone(P.escolher(reg, [i], agora, 22))
        def v(vid, priv='private', **st):
            return {'id': vid, 'snippet': {'title': 'T', 'tags': [i], 'channelId': 'C', 'publishedAt': 'x'}, 'status': {'privacyStatus': priv, **st}}
        if not reg['videos'][i].get('video_id'):
            r = json.loads(json.dumps(reg)); P.conciliar(r, [v(velho)], {}, 'C'); self.assertNotIn('video_id', r['videos'][i]); self.assertEqual(P.situacao(r['videos'][i], agora), 'AGUARDA_SUBSTITUTO')
            r = json.loads(json.dumps(reg)); P.conciliar(r, [v(velho), v('NOVO', publishAt='2026-12-26T22:00:00Z')], {}, 'C')
            self.assertEqual((r['videos'][i]['video_id'], r['videos'][i]['estado'], P.situacao(r['videos'][i], agora)), ('NOVO', 'enviado', 'AGENDADO'))
        for ruim in (v(velho, 'public'), v(velho, publishAt='2026-12-26T22:00:00Z')):
            with self.assertRaises(P.ReciboDivergente):
                P.conciliar(json.loads(json.dumps(reg)), [ruim], {}, 'C')

    def test_recibo_do_studio_ocupa_o_dia(self):
        reg = {'videos': {'ei-003-x': {'estado': 'enviado', 'video_id': 'v', 'publicar_em': '2026-12-26T22:00:00Z'}}}
        self.assertEqual(P.iso(P.proxima_vaga(reg, datetime(2026, 12, 26, 4, tzinfo=timezone.utc), 22)), '2026-12-27T22:00:00Z')

    def test_agendado_nao_e_publicado(self):
        e = {'estado': 'enviado', 'video_id': 'v', 'publicar_em': '2026-12-26T22:00:00Z'}
        self.assertEqual(P.situacao(e, datetime(2026, 12, 26, 12, tzinfo=timezone.utc)), 'AGENDADO')
        self.assertEqual(P.situacao(e, datetime(2026, 12, 26, 23, tzinfo=timezone.utc)), 'A_CONFERIR')
        self.assertEqual(P.situacao({**e, 'publico_em': 'x'}, datetime(2026, 12, 26, 23, tzinfo=timezone.utc)), 'PUBLICADO')

    def test_pico_segue_o_termo(self):
        r = {'cenas': [{'visual': {'tipo': 'virada'}}, {'visual': {'tipo': 'virada'}}]}
        m = {'lufs_integrado': -15.6, 'pico_dbtp': -1.3, 'trechos_pretos': 0, 'congelamentos': 0}
        self.assertFalse(M.avaliar(m, 75.0, r['cenas'])['pico_ate_-1.5dBTP'])
        self.assertTrue(M.avaliar({**m, 'pico_dbtp': -1.5}, 75.0, r['cenas'])['pico_ate_-1.5dBTP'])

    def test_metricas_privadas_por_padrao(self):
        self.assertFalse(P.ler(P.CONFIG)['metricas_publicas'])
        buf = io.StringIO()
        with mock.patch.object(Y, 'configurado', lambda *a: True), mock.patch.object(Y, 'token', side_effect=AssertionError), \
                contextlib.redirect_stdout(buf):
            A.main()
        self.assertIn('privad', buf.getvalue())


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestEstoque(unittest.TestCase):
    def test_conta_so_versao_atual_aprovada_e_nao_publicada(self):
        self.assertIsNotNone(E)
        fila = ['ei-001-pum-mundial', 'ei-002-caixa-dagua-laje', 'ei-003-ciclovia-tim-maia']
        man = {'ei-001-pum-mundial': {'versao': E.versao('ei-001-pum-mundial'), 'aprovado': True, 'em': '2026-12-26T05:00:00Z'},
               'ei-002-caixa-dagua-laje': {'versao': 'velha', 'aprovado': True}}
        s = E.situacao(fila, {'videos': {'ei-003-ciclovia-tim-maia': {'estado': 'enviado'}}}, man, agora=datetime(2026, 12, 27, tzinfo=timezone.utc))
        self.assertEqual(s['prontos'], ['ei-001-pum-mundial']); self.assertEqual(s['renderizar'], ['ei-002-caixa-dagua-laje'])
        self.assertEqual((s['dias_de_roteiro'], s['faltam_roteiros'], s['faltam_mp4']), (2, 12, 6))


if __name__ == '__main__':
    unittest.main()
