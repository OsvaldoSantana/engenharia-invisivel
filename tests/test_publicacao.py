"""Publicação e aprendizado, sem rede."""
import contextlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

try:
    from ei.producao import aprendizado as A, publicacao as P, youtube as Y
    TEM = True
except ImportError:
    TEM = False
RAIZ = Path(__file__).resolve().parents[1]
AGORA = datetime(2026, 12, 22, 13, 17, tzinfo=timezone.utc)
FILA = ['ei-001-a', 'ei-002-b']


def video(tag, vid='v1', **status):
    return {'id': vid, 'snippet': {'tags': [tag], 'channelId': 'C', 'publishedAt': '2026-12-22T14:00:00Z'}, 'status': status}


class Resp:
    def __init__(self, status, corpo=None, headers=None):
        self.status_code, self._c, self.headers, self.text = status, corpo, headers or {}, 'x'

    def json(self):
        return self._c


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestFila(unittest.TestCase):
    def test_teto_explicito_de_um_por_dia_e_no_maximo_um_dia_a_frente(self):  # padrão atual é sem teto (cadência 27/dez/2026)
        reg = {'videos': {}}
        self.assertEqual(P.escolher(reg, FILA, AGORA, 22), 'ei-001-a')
        reg['videos']['ei-001-a'] = {'estado': 'enviado', 'publicar_em': '2026-12-22T22:00:00Z'}
        self.assertEqual(P.iso(P.proxima_vaga(reg, AGORA, 22, 1)), '2026-12-23T22:00:00Z')
        self.assertEqual(P.escolher(reg, FILA, AGORA, 22), 'ei-002-b')
        reg['videos']['x'] = {'estado': 'enviado', 'publicar_em': '2026-12-23T22:00:00Z'}
        self.assertIsNone(P.escolher(reg, FILA, AGORA, 22, 1))

    def test_vaga_em_cima_da_hora_passa_para_amanha(self):
        self.assertEqual(P.iso(P.proxima_vaga({'videos': {}}, AGORA.replace(hour=21, minute=30), 22)), '2026-12-23T22:00:00Z')

    def test_envio_incerto_nao_e_repetido_e_e_conciliado_pela_tag(self):
        reg = {'videos': {'ei-001-a': {'estado': 'enviando', 'publicar_em': '2026-12-22T22:00:00Z'}}}
        self.assertEqual(P.conciliar(reg, []), ['ei-001-a'])
        self.assertEqual(P.escolher(reg, FILA, AGORA, 22), 'ei-002-b')
        self.assertEqual(P.conciliar(reg, [video('ei-001-a', publishAt='2026-12-22T22:00:00Z')]), [])
        self.assertEqual(reg['videos']['ei-001-a']['video_id'], 'v1')

    def test_fila_do_canal_tem_roteiro_e_corpo_valido(self):
        cfg = json.loads((RAIZ / 'config/canal.json').read_text(encoding='utf-8'))
        for i in cfg['fila']:
            c = P.corpo_do_video(P.carregar(RAIZ / 'roteiros' / f'{i}.json'), ['Foto: Fulano · CC BY 2.0'], AGORA)
            self.assertEqual(c['snippet']['tags'][0], i)
            self.assertIn('Foto: Fulano', c['snippet']['description'])
            self.assertEqual(c['status']['privacyStatus'], 'private')
            self.assertEqual(c['status']['publishAt'], '2026-12-22T13:17:00Z')


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestEnvio(unittest.TestCase):
    def conferir(self, canal='C', analytics=None, ligada=True, homs=None, man=None):
        pedidos = []
        def get(url, params, _tk):
            pedidos.append(url)
            if url.endswith('/channels'):
                return {'items': [{'id': canal, 'snippet': {'title': 'Engenharia Invisível'},
                                   'contentDetails': {'relatedPlaylists': {'uploads': 'U'}}}]}
            if url.endswith('/playlistItems'):
                return {'items': []}
            if url == Y.ANALYTICS:
                if analytics:
                    raise analytics
                return {'rows': [[987654]]}
            return {'items': [video('outra', 'v9', privacyStatus='private', publishAt='2026-12-26T22:00:00Z')]}
        reg = {'canal_id': 'C', 'videos': {'ei-003-x': {'estado': 'enviado', 'video_id': 'v9', 'publicar_em': '2026-12-26T22:00:00Z'}}}
        cfg = {'nome': 'Engenharia Invisível', 'fila': ['ei-001-pum-mundial', 'ei-003-x'],
               'publicacao': {'ligada': ligada, 'aprovacao': 'x', 'hora_utc': 22, 'por_dia': 1, 'revisores_independentes': ['dot']}}
        antes = json.dumps(reg); saida = io.StringIO()
        with mock.patch.object(Y, 'token', lambda: 't'), mock.patch.object(P, 'gravar') as g, \
                mock.patch.object(Y, 'enviar_video') as env, contextlib.redirect_stdout(saida):
            P.conferir(cfg, reg, AGORA, homs or {}, man or {}, get=get)
        g.assert_not_called(); env.assert_not_called(); self.assertEqual(json.dumps(reg), antes)
        return saida.getvalue(), pedidos

    def test_dry_run_le_tudo_sem_gravar_nem_mostrar_metricas(self):
        texto, pedidos = self.conferir()
        self.assertIn(Y.ANALYTICS, pedidos)
        self.assertIn('ei-003-x: AGENDADO, achado no canal', texto)
        self.assertIn('Na fila: 1; homologados: 0. Agora iria: nada.', texto)
        self.assertNotIn('987654', texto)

    def test_dry_run_desligado_nao_diz_que_enviaria(self):
        i = 'ei-001-pum-mundial'; h, m = {i: {}}, {i: {}}
        with mock.patch.object(P.homologacao, 'motivos', lambda h, *a: [] if h is not None else ['x']):
            self.assertIn(f'Agora iria: {i}', self.conferir(homs=h, man=m)[0])
        texto = self.conferir(homs=h, man=m, ligada=False)[0]
        self.assertIn('DESLIGADA', texto); self.assertIn('Agora iria: nada', texto)

    def test_dry_run_reprova_canal_errado_e_analytics_recusado(self):
        with self.assertRaises(Y.CanalErrado):
            self.conferir(canal='OUTRO')
        with self.assertRaises(RuntimeError):
            self.conferir(analytics=RuntimeError('403'))

    def test_dry_run_sem_segredos_falha(self):
        with mock.patch.object(Y, 'configurado', lambda: False), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as e:
                P.main(['conferir'])
        self.assertEqual(e.exception.code, 2)

    def test_canal_errado_e_barrado(self):
        def get(_u, _p, _t):
            return {'items': [{'id': 'T', 'snippet': {'title': 'Histórias da Tronqueira'}}]}
        with self.assertRaises(Y.CanalErrado):
            Y.conferir_canal('t', 'Engenharia Invisível', get=get)
        certo = lambda *_: {'items': [{'id': 'E', 'snippet': {'title': 'engenharia invisivel'}}]}
        self.assertEqual(Y.conferir_canal('t', 'Engenharia Invisível', get=certo)['id'], 'E')
        with self.assertRaises(Y.CanalErrado):
            Y.conferir_canal('t', 'Engenharia Invisível', 'OUTRO', get=certo)

    def test_envio_retomavel(self):
        http = mock.Mock(); http.post.return_value = Resp(200, headers={'Location': 'u'})
        http.put.side_effect = [Resp(308, headers={'Range': 'bytes=0-1'}), Resp(200, {'id': 'ok'})]
        with tempfile.NamedTemporaryFile() as f:
            f.write(b'abcd'); f.flush()
            self.assertEqual(Y.enviar_video('t', f.name, {}, http), 'ok')
        self.assertEqual(http.put.call_args.kwargs['headers']['Content-Range'], 'bytes 2-3/4')
        http.post.return_value = Resp(403)
        with self.assertRaises(Y.EnvioRecusado), tempfile.NamedTemporaryFile() as f:
            Y.enviar_video('t', f.name, {}, http)


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestAprendizado(unittest.TestCase):
    FICHA = {'id': 'ei-001-a', 'video_id': 'v', 'titulo': 'T', 'formula': 'F6', 'duracao_s': 10.0, 'linha_do_tempo': [
        {'inicio': i * 2.5, 'dur': 2.5, 'tipo': t, 'modo': None, 'fala': f'fala {i}', 'giria': i == 2}
        for i, t in enumerate(['gancho', 'conta', 'raiox', 'fim'])]}
    CURVA = [[0, 1.0], [.25, .9], [.5, .4], [.75, .38], [1, .35]]

    def videos(self, n, views=500):
        return [{**self.FICHA, 'id': f'v{k}', 'metricas': {'views': views, 'completo': True},
                 'perdas': A.perdas(self.FICHA, self.CURVA)} for k in range(n)]

    def test_acha_a_cena_que_perdeu_gente(self):
        p = A.perdas(self.FICHA, self.CURVA)
        self.assertEqual(max(p, key=lambda c: c['perda_pp_s'])['cena'], 1)
        self.assertAlmostEqual(p[1]['perda_pp_s'], 20.0)
        self.assertEqual(A.perdas(self.FICHA, []), [])

    def test_so_compara_com_videos_bastantes(self):
        self.assertIn('Cedo demais', A.relatorio(self.videos(4), AGORA))
        self.assertIn('| com gíria | 5 |', A.relatorio(self.videos(5), AGORA))
        self.assertIn('Ainda sem curva', A.relatorio(self.videos(5, views=20), AGORA))

    def test_medir_sem_curva_nao_quebra(self):
        def get(_u, p, _t):
            if p['metrics'] == 'audienceWatchRatio':
                raise A.HTTPError('u', 400, 'x', {}, None)
            return {'columnHeaders': [{'name': 'views'}], 'rows': [[7]]}
        m = A.medir('t', self.FICHA, AGORA - timedelta(days=2), AGORA, get)
        self.assertEqual((m['views'], m['curva'], m['completo']), (7, [], False))


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestRegistroMultiplataforma(unittest.TestCase):
    def test_ja_publicado_por_plataforma_sem_contaminar_a_outra(self):
        reg = {'videos': {'ei-003-x': {'estado': 'enviado', 'video_id': 'QJ-M1BNccgE'}},
               'plataformas': {'ei-001-a': {'instagram': {'id': '179', 'url': 'https://www.instagram.com/reel/x/'}}}}
        self.assertTrue(P.ja_publicado(reg, 'ei-001-a', 'instagram'))
        self.assertFalse(P.ja_publicado(reg, 'ei-001-a', 'youtube'))       # IG não tira da fila do YouTube
        self.assertTrue(P.ja_publicado(reg, 'ei-003-x', 'youtube'))        # legado videos conta
        self.assertFalse(P.ja_publicado(reg, 'ei-003-x', 'tiktok'))
        reg['videos']['ei-002-b'] = {'estado': 'enviando'}                  # incerto: não reenviar
        self.assertTrue(P.ja_publicado(reg, 'ei-002-b', 'youtube'))
        with self.assertRaises(ValueError):
            P.ja_publicado(reg, 'ei-001-a', 'orkut')

    def test_registrar_recusa_duplicar_e_nao_inventa_views(self):
        reg = {'videos': {}}
        e = P.registrar_plataforma(reg, 'ei-001-a', 'instagram',
                                   {'id': '179', 'url': 'https://www.instagram.com/reel/x/',
                                    'publicado_em': '2026-12-27T12:53:00-03:00', 'origem': 'teste'})
        self.assertIsNone(e['views_d1']); self.assertIsNone(e['views_d7']); self.assertIsNone(e['mp4_sha256'])
        with self.assertRaises(P.ReciboDivergente):
            P.registrar_plataforma(reg, 'ei-001-a', 'instagram',
                                   {'id': '180', 'url': 'https://www.instagram.com/reel/y/',
                                    'publicado_em': '2026-12-28', 'origem': 'teste'})
        with self.assertRaises(ValueError):
            P.registrar_plataforma(reg, 'ei-002-b', 'tiktok', {'id': '1'})

    def test_backfill_fase0_fatos_datados_e_fila_do_youtube_intacta(self):
        reg = json.loads((RAIZ / 'dados/publicacoes.json').read_text(encoding='utf-8'))
        ig = {i: reg['plataformas'][i]['instagram'] for i in
              ('ei-001-pum-mundial', 'ei-003-ciclovia-tim-maia', 'ei-014-elefante-ou-salto-fino')}
        self.assertEqual(ig['ei-003-ciclovia-tim-maia']['observacoes_views'][0]['views'], 1501)
        self.assertEqual(ig['ei-014-elefante-ou-salto-fino']['observacoes_views'][0]['views'], 1345)
        for e in ig.values():      # D+1/D+7 só existem se uma observação com a janela vencida os sustenta
            for campo, horas in (('views_d1', 24), ('views_d7', 168)):
                vencidas = [o['views'] for o in e.get('observacoes', []) if (o.get('idade_h') or 0) >= horas and o.get('views') is not None]
                self.assertEqual(e[campo], vencidas[0] if vencidas else None, campo)
        self.assertEqual(reg['videos']['ei-003-ciclovia-tim-maia']['video_id'], 'QJ-M1BNccgE')
        self.assertTrue(P.ja_publicado(reg, 'ei-003-ciclovia-tim-maia', 'youtube'))
        # Desde 02/01/2027 o EI-001 está no YouTube e não pode voltar para a fila. Sem esse registro, só o do Instagram
        # não conta como YouTube: outra plataforma não trava a fila.
        self.assertTrue(P.ja_publicado(reg, 'ei-001-pum-mundial', 'youtube'))
        self.assertIsNone(P.escolher(reg, ['ei-001-pum-mundial'], AGORA, 22))
        reg['plataformas']['ei-001-pum-mundial'].pop('youtube')
        self.assertFalse(P.ja_publicado(reg, 'ei-001-pum-mundial', 'youtube'))
        self.assertEqual(P.escolher(reg, ['ei-001-pum-mundial'], AGORA, 22), 'ei-001-pum-mundial')

    def test_declaracao_ia_conservadora_no_corpo_e_sem_teto_diario(self):
        roteiro = {'titulo': 'T', 'descricao': 'D', 'id': 'ei-001-a', 'tags': []}
        c = P.corpo_do_video(roteiro, [], AGORA)
        self.assertIs(c['status']['containsSyntheticMedia'], True)
        self.assertIn('voz sintética', c['snippet']['description'])
        self.assertEqual(P.DECLARACAO_IA, {'youtube': True, 'instagram': True, 'facebook': True, 'tiktok': True})
        reg = {'videos': {f'ei-00{k}-x': {'estado': 'enviado', 'publicar_em': '2026-12-22T22:00:00Z'} for k in range(3)}}
        self.assertEqual(P.iso(P.proxima_vaga(reg, AGORA, 22, None)), '2026-12-22T22:00:00Z')   # sem limite diário
        self.assertEqual(P.iso(P.proxima_vaga(reg, AGORA, 22, 1)), '2026-12-23T22:00:00Z')      # teto explícito segue valendo
        cfg = json.loads((RAIZ / 'config/canal.json').read_text(encoding='utf-8'))
        self.assertIsNone(cfg['publicacao']['por_dia']); self.assertIsNone(cfg['cadencia']['views_gatilho'])
        self.assertEqual((cfg['cadencia']['limite_diario'], cfg['cadencia']['horas_minimas']), (3, 3))   # 02/01/2027


if __name__ == '__main__':
    unittest.main()
