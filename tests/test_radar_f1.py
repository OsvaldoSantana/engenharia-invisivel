"""Testes do radar F1: parse de feeds, filtro, pontuação, risco e pauta (fixtures)."""
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from ei.producao.radar_f1 import (Item, avaliar, carregar_manuais, deduplicar,
                                  parse_data, parse_feed, render_md, varrer)

AGORA = datetime(2026, 12, 27, 17, 0, tzinfo=timezone.utc)
FEED_AGENCIA = {'nome': 'Agência Teste', 'tipo': 'agencia', 'peso_fonte': 20,
                'url': 'https://exemplo.invalid/rss'}
FEED_AGREGADOR = {'nome': 'Agregador Teste', 'tipo': 'agregador', 'peso_fonte': 10,
                  'url': 'https://exemplo.invalid/busca'}

RSS = b'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Teste</title>
<item><title>Ponte cedeu apos chuvas e rodovia foi interditada</title>
<link>https://exemplo.invalid/ponte</link>
<pubDate>Sun, 20 Dec 2026 13:00:00 -0300</pubDate>
<description>Boletim oficial contou 34 interdicoes. Nao houve vitimas.</description></item>
<item><title>Time desabou no segundo tempo e perdeu o jogo de futebol</title>
<link>https://exemplo.invalid/jogo</link>
<pubDate>Sun, 27 Dec 2026 10:00:00 -0300</pubDate>
<description>Derrota do time da casa.</description></item>
</channel></rss>'''

ATOM = '''<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>Teste</title>
<entry><title>Cobertura de quadra foi arrancada pelo vento</title>
<link href="https://exemplo.invalid/cobertura"/>
<published>2026-12-26T20:00:00-03:00</published>
<summary>Rajadas de 90 km/h. Ninguem ficou ferido.</summary></entry>
</feed>'''.encode('utf-8')

RSS_AGREGADOR = b'''<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>Muro desabou apos chuva forte - Jornal da Cidade</title>
<link>https://agregador.invalid/redirect/1</link>
<pubDate>Fri, 18 Dec 2026 09:00:00 -0300</pubDate>
<description>Familia ficou desalojada.</description></item>
</channel></rss>'''


def item(titulo, resumo='', dias_atras=1, peso=16, link='https://exemplo.invalid/x'):
    from datetime import timedelta
    dt = AGORA - timedelta(days=dias_atras)
    return Item(titulo=titulo, link=link, fonte='Veículo Teste', tipo_fonte='veiculo',
                peso_fonte=peso, publicado_em=dt.isoformat(), resumo=resumo)


class ParseTests(unittest.TestCase):
    def test_rss_e_data_rfc822(self):
        itens = parse_feed(RSS, FEED_AGENCIA)
        self.assertEqual(len(itens), 2)
        self.assertEqual(itens[0].publicado_em, '2026-12-20T16:00:00+00:00')
        self.assertEqual(itens[0].peso_fonte, 20)

    def test_atom_e_data_iso(self):
        itens = parse_feed(ATOM, FEED_AGENCIA)
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0].link, 'https://exemplo.invalid/cobertura')
        self.assertEqual(itens[0].publicado_em, '2026-12-26T23:00:00+00:00')

    def test_agregador_separa_fonte_original(self):
        itens = parse_feed(RSS_AGREGADOR, FEED_AGREGADOR)
        self.assertEqual(itens[0].titulo, 'Muro desabou apos chuva forte')
        self.assertEqual(itens[0].fonte_original, 'Jornal da Cidade')

    def test_parse_data_invalida(self):
        self.assertIsNone(parse_data('ontem de manhã'))
        self.assertIsNone(parse_data(None))


class AvaliacaoTests(unittest.TestCase):
    def test_caso_real_sem_vitimas_nao_e_sensivel(self):
        c = avaliar(item('Ponte cedeu após chuvas e rodovia foi interditada',
                         'Não houve vítimas. Boletim oficial.'), AGORA, 21)
        self.assertIsNotNone(c)
        self.assertFalse(c.sensivel)
        self.assertEqual(c.estrutura, 'ponte')
        self.assertIn('correnteza', c.conta_sugerida['conta'])
        self.assertGreater(c.pontuacao['total'], 60)

    def test_negacao_de_feridos_nao_marca_sensivel(self):
        c = avaliar(item('Cobertura de quadra foi arrancada pelo vento',
                         'Ninguém ficou ferido.'), AGORA, 21)
        self.assertFalse(c.sensivel)
        self.assertIn('sucção', c.conta_sugerida['conta'])

    def test_vitimas_marca_sensivel_e_penaliza(self):
        sem = avaliar(item('Ponte desabou após rompimento de barragem',
                           'Trecho interditado.'), AGORA, 21)
        com = avaliar(item('Ponte desabou após rompimento de barragem',
                           'Uma ocupante morreu e outra ficou ferida.'), AGORA, 21)
        self.assertTrue(com.sensivel)
        self.assertEqual(com.risco['nivel'], 'sensivel')
        self.assertLess(com.pontuacao['total'], sem.pontuacao['total'])

    def test_culpa_marca_sensivel_mas_predio_condenado_nao(self):
        culpa = avaliar(item('Prédio desabou; engenheiro foi indiciado por negligência'),
                        AGORA, 21)
        condenado = avaliar(item('Prédio condenado pela Defesa Civil é interditado',
                                 'Rachaduras na estrutura.'), AGORA, 21)
        self.assertTrue(culpa.sensivel)
        self.assertFalse(condenado.sensivel)

    def test_metafora_esportiva_rejeitada(self):
        self.assertIsNone(avaliar(
            item('Time desabou no segundo tempo e perdeu o jogo de futebol'), AGORA, 21))
        self.assertIsNone(avaliar(
            item('Bolsa desabou com queda das ações'), AGORA, 21))

    def test_sem_estrutura_ou_sem_evento_rejeitado(self):
        self.assertIsNone(avaliar(item('Ponte nova será inaugurada em março'), AGORA, 21))
        self.assertIsNone(avaliar(item('Chuva forte atinge a capital'), AGORA, 21))

    def test_fora_da_janela_rejeitado_e_atualidade_decai(self):
        velho = item('Muro desabou após chuva', dias_atras=40)
        self.assertIsNone(avaliar(velho, AGORA, 21))
        novo = avaliar(item('Muro desabou após chuva', dias_atras=1), AGORA, 21)
        medio = avaliar(item('Muro desabou após chuva', dias_atras=10), AGORA, 21)
        self.assertGreater(novo.pontuacao['atualidade'], medio.pontuacao['atualidade'])
        self.assertIn('empuxo', novo.conta_sugerida['conta'])

    def test_conta_caixa_dagua(self):
        c = avaliar(item("Caixa d'água tombou na ventania e prédios foram interditados",
                         'Rajadas de 70 km/h. Não houve registro de vítimas. '
                         'Mais de 860 pessoas ficaram desalojadas.', dias_atras=18),
                    AGORA, 21)
        self.assertFalse(c.sensivel)
        self.assertEqual(c.risco['nivel'], 'atencao')
        self.assertIn('massa da água', c.conta_sugerida['conta'])

    def test_presente_e_casa_como_estrutura(self):
        c = avaliar(item('Casa de três andares desaba após chuva forte',
                         'Bombeiros relataram mortes no episódio.'), AGORA, 21)
        self.assertIsNotNone(c)
        self.assertTrue(c.sensivel)

    def test_dedup_mantem_fonte_mais_pesada(self):
        a = avaliar(item('Ponte cedeu após chuvas', peso=10,
                         link='https://agregador.invalid/r'), AGORA, 21)
        b = avaliar(item('Ponte cedeu após chuvas', peso=20,
                         link='https://agencia.invalid/ponte'), AGORA, 21)
        unicos = deduplicar([a, b])
        self.assertEqual(len(unicos), 1)
        self.assertEqual(unicos[0].link, 'https://agencia.invalid/ponte')


class VarrerTests(unittest.TestCase):
    def test_feed_que_falha_e_registrado_sem_derrubar_varredura(self):
        def abrir(req, timeout=None):
            raise OSError('rede bloqueada (fixture)')
        pauta = varrer(feeds=[FEED_AGENCIA], agora=AGORA, abrir=abrir, pausa=0,
                       manuais=[Item(**{**item('Muro desabou após chuva forte').__dict__, 'origem': 'manual'})])
        self.assertFalse(pauta['feeds'][0]['ok'])
        self.assertIn('rede bloqueada', pauta['feeds'][0]['erro'])
        self.assertEqual(len(pauta['candidatos']), 1)
        self.assertEqual(pauta['candidatos'][0]['origem'], 'manual')

    def test_manual_rotulado_e_sensivel_separado(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / 'manuais.json'
            caminho.write_text(json.dumps([
                {'titulo': 'Barragem rompeu e ponte desabou', 'link': 'https://x.invalid/1',
                 'fonte': 'Regional', 'peso_fonte': 12,
                 'publicado_em': '2026-12-25T12:00:00+00:00',
                 'resumo': 'Um morador morreu.'},
                {'titulo': 'Marquise desabou na calçada', 'link': 'https://x.invalid/2',
                 'fonte': 'Regional', 'peso_fonte': 12,
                 'publicado_em': '2026-12-26T12:00:00+00:00',
                 'resumo': 'Sem vítimas.'},
            ]), encoding='utf-8')
            pauta = varrer(feeds=[], agora=AGORA, pausa=0,
                           manuais=carregar_manuais(caminho))
        self.assertEqual(len(pauta['sensiveis']), 1)
        self.assertEqual(len(pauta['candidatos']), 1)
        self.assertEqual(pauta['candidatos'][0]['origem'], 'manual')
        md = render_md(pauta)
        self.assertIn('Sensíveis — só com homologação', md)
        self.assertIn('origem: manual', md)
        self.assertIn('momento fletor', md)


if __name__ == '__main__':
    unittest.main()
