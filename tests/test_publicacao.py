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
    return {'id': vid, 'snippet': {'tags': [tag], 'publishedAt': '2026-12-22T14:00:00Z'}, 'status': status}


class Resp:
    def __init__(self, status, corpo=None, headers=None):
        self.status_code, self._c, self.headers, self.text = status, corpo, headers or {}, 'x'

    def json(self):
        return self._c


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestFila(unittest.TestCase):
    def test_um_por_dia_e_no_maximo_um_dia_a_frente(self):
        reg = {'videos': {}}
        self.assertEqual(P.escolher(reg, FILA, AGORA, 22), 'ei-001-a')
        reg['videos']['ei-001-a'] = {'estado': 'enviado', 'publicar_em': '2026-12-22T22:00:00Z'}
        self.assertEqual(P.iso(P.proxima_vaga(reg, AGORA, 22)), '2026-12-23T22:00:00Z')
        self.assertEqual(P.escolher(reg, FILA, AGORA, 22), 'ei-002-b')
        reg['videos']['x'] = {'estado': 'enviado', 'publicar_em': '2026-12-23T22:00:00Z'}
        self.assertIsNone(P.escolher(reg, FILA, AGORA, 22))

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
    def rodar(self, erro=None, aprovado=True):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); i = 'ei-001-pum-mundial'; (d / i).mkdir(); (d / i / f'{i}.mp4').write_bytes(b'x')
            (d / i / 'relatorio.json').write_text(json.dumps({'id': i, 'aprovado': aprovado, 'rascunho': False, 'duracao_s': 70,
                                                              'segundos_de_render': 60, 'linha_do_tempo': []}))
            reg = d / 'reg.json'
            P.gravar(reg, {'canal_id': 'C', 'videos': {i: {'estado': 'enviando', 'publicar_em': '2026-12-22T22:00:00Z'}}})
            with mock.patch.multiple(P, REGISTRO=reg, FICHAS=d / 'f'), mock.patch.multiple(
                    Y, token=lambda: 't', conferir_canal=lambda *a, **k: {}, enviar_video=mock.Mock(side_effect=erro, return_value='vid')):
                try:
                    P.main(['enviar', i, '--saida', str(d)])
                except (Exception, SystemExit) as e:
                    return e, P.ler(reg)['videos'].get(i)
                return None, P.ler(reg)['videos'][i]

    def test_sucesso_guarda_recibo(self):
        e, r = self.rodar()
        self.assertIsNone(e); self.assertEqual((r['estado'], r['video_id']), ('enviado', 'vid'))

    def test_recusa_certa_libera_e_queda_no_meio_trava(self):
        self.assertIsNone(self.rodar(Y.EnvioRecusado('400'))[1])
        self.assertTrue(self.rodar(RuntimeError('caiu'))[1]['tentado'])

    def test_qa_reprovado_nao_envia(self):
        e, r = self.rodar(aprovado=False)
        self.assertIsInstance(e, SystemExit); self.assertEqual(r['estado'], 'enviando')

    def conferir(self, canal='C', analytics=None):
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
               'publicacao': {'hora_utc': 22, 'por_dia': 1, 'exige_aprovacao_da_versao': True, 'versoes_aprovadas': {}}}
        antes = json.dumps(reg); saida = io.StringIO()
        with mock.patch.object(Y, 'token', lambda: 't'), mock.patch.object(P, 'gravar') as g, \
                mock.patch.object(Y, 'enviar_video') as env, contextlib.redirect_stdout(saida):
            P.conferir(cfg, reg, AGORA, get=get)
        g.assert_not_called(); env.assert_not_called(); self.assertEqual(json.dumps(reg), antes)
        return saida.getvalue(), pedidos

    def test_dry_run_le_tudo_sem_gravar_nem_mostrar_metricas(self):
        texto, pedidos = self.conferir()
        self.assertIn(Y.ANALYTICS, pedidos)
        self.assertIn('ei-003-x: AGENDADO, no canal como private, agenda 2026-12-26T22:00:00Z', texto)
        self.assertIn('Na fila: 1; liberados: 0. Agora iria: nada.', texto)
        self.assertNotIn('987654', texto)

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


if __name__ == '__main__':
    unittest.main()
