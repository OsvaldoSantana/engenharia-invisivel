"""QA de planos mensurável (qa_planos.py): roteiro bom passa, ruim
reprova item a item, legado sem declaração não quebra."""
import copy
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'src'))

from ei.producao import qa_planos as Q  # noqa: E402


def _cena(plano, recurso, estimulo, modo='contexto', fala='uma fala qualquer aqui', **kw):
    c = {'fala': fala, 'visual': {'tipo': 'varal', 'modo': modo},
         'plano': plano, 'recurso_didatico': recurso,
         'estimulo_em_s': estimulo, 'duracao_s': 3.0}
    c.update(kw)
    return c


def _bom():
    # 8 cenas x 3 s = 24 s; mini na cena 1 (12,5%), principal na 4 (50%)
    return {'id': 'ei-049-teste', 'cenas': [
        _cena('geral', [], [0.0, 1.5], modo='abertura'),
        _cena('close_personagem', ['objeto_conhecido'], [0.0, 1.4],
              payoff='mini'),
        _cena('diagrama', ['seta_proporcional'], [0.0, 1.5], modo='conta'),
        _cena('zoom_detalhe', ['zoom_ponto_critico'], [0.0, 1.5]),
        _cena('comparacao', ['comparacao_escala'], [0.0, 1.5],
              modo='payoff', payoff='principal'),
        _cena('raio_x', ['raio_x'], [0.0, 1.5], modo='conta'),
        _cena('antes_depois', ['antes_depois'], [0.0, 1.5]),
        _cena('close_objeto', [], [0.0, 1.5], modo='fechamento'),
    ]}


class TestQAPlanos(unittest.TestCase):
    def test_roteiro_bom_aprova_com_metricas(self):
        rel = Q.validar(_bom())
        self.assertTrue(rel['aplicavel'])
        self.assertEqual(rel['problemas'], [])
        self.assertTrue(rel['aprovado'])
        self.assertGreaterEqual(rel['metricas']['planos_distintos'], 4)
        self.assertLessEqual(rel['metricas']['maior_tempo_sem_estimulo_s'], 3.0)
        self.assertLessEqual(rel['metricas']['mini_payoff_frac'], 0.25)
        self.assertLessEqual(rel['metricas']['payoff_frac'], 0.60)

    def test_legado_sem_declaracao_nao_quebra(self):
        legado = {'id': 'ei-006-pilar-dentro-do-rio',
                  'cenas': [{'fala': 'oi', 'visual': {'tipo': 'x'}}] * 5}
        rel = Q.validar(legado)
        self.assertFalse(rel['aplicavel'])
        self.assertTrue(rel['aprovado'])
        self.assertEqual(rel['problemas'], [])

    def test_lote5_sem_declaracao_e_aplicavel_e_reprova(self):
        r = {'id': 'ei-050-sem-declaracao',
             'cenas': [{'fala': 'oi mundo', 'visual': {'tipo': 'x'}}] * 5}
        rel = Q.validar(r)
        self.assertTrue(rel['aplicavel'])
        self.assertFalse(rel['aprovado'])
        self.assertTrue(any('sem declaração' in p for p in rel['problemas']))

    def test_declaracao_parcial_reprova(self):
        r = _bom(); r['id'] = 'ei-020-parcial'
        del r['cenas'][3]['plano']
        prob = Q.problemas(r)
        self.assertTrue(any('cena 3' in p and 'plano' in p for p in prob))

    def test_poucos_planos_e_repeticao_consecutiva(self):
        r = _bom()
        for c in r['cenas']:
            c['plano'] = 'geral'
        r['cenas'][4]['plano'] = 'comparacao'
        prob = Q.problemas(r)
        self.assertTrue(any('planos distintos' in p for p in prob))
        self.assertTrue(any('repetido em cenas consecutivas' in p for p in prob))

    def test_tempo_sem_estimulo(self):
        r = _bom()
        r['cenas'][2]['duracao_s'] = 7.0
        r['cenas'][2]['estimulo_em_s'] = [0.0]
        prob = Q.problemas(r)
        self.assertTrue(any('sem estímulo' in p for p in prob))

    def test_cena_de_conta_sem_recurso_e_vazio_fora_de_ritual(self):
        r = _bom()
        r['cenas'][2]['recurso_didatico'] = []      # conta sem recurso
        r['cenas'][3]['recurso_didatico'] = []      # vazio fora de ritual
        prob = Q.problemas(r)
        self.assertTrue(any('cena de conta sem recurso' in p for p in prob))
        self.assertTrue(any('vazio fora de' in p for p in prob))

    def test_payoff_sem_comparacao_e_tarde(self):
        r = _bom()
        r['cenas'][4]['plano'] = 'geral'
        r['cenas'][4]['recurso_didatico'] = ['contagem']
        prob = Q.problemas(r)
        self.assertTrue(any('payoff sem comparação' in p for p in prob))
        r2 = _bom()
        del r2['cenas'][4]['payoff']
        r2['cenas'][7]['payoff'] = 'principal'      # 87,5% > 60%
        r2['cenas'][7]['plano'] = 'comparacao'
        prob2 = Q.problemas(r2)
        self.assertTrue(any('payoff principal aos' in p for p in prob2))

    def test_mini_payoff_tarde_ou_ausente(self):
        r = _bom(); del r['cenas'][1]['payoff']
        self.assertTrue(any('mini-revelação não declarada' in p
                            for p in Q.problemas(r)))
        r2 = _bom(); del r2['cenas'][1]['payoff']
        r2['cenas'][3]['payoff'] = 'mini'           # 37,5% > 25%
        self.assertTrue(any('mini-revelação aos' in p
                            for p in Q.problemas(r2)))

    def test_vocabulario_fechado_e_estimulo_fora_da_cena(self):
        r = _bom()
        r['cenas'][1]['plano'] = 'plano_medio'
        r['cenas'][1]['recurso_didatico'] = ['efeito_legal']
        r['cenas'][1]['estimulo_em_s'] = [0.0, 9.9]
        prob = Q.problemas(r)
        self.assertTrue(any('plano desconhecido' in p for p in prob))
        self.assertTrue(any('recurso_didatico desconhecido' in p for p in prob))
        self.assertTrue(any('fora da cena' in p for p in prob))

    def test_duracoes_externas_substituem_estimativa(self):
        r = _bom()
        for c in r['cenas']:
            del c['duracao_s']
        # durações reais curtas: estímulo declarado continua dentro
        rel = Q.validar(r, duracoes=[2.0] * 8)
        self.assertEqual(rel['problemas'], [])
        # cena longa sem estímulo no meio reprova com duração real
        rel2 = Q.validar(r, duracoes=[2, 2, 9, 2, 2, 2, 2, 2])
        self.assertTrue(any('sem estímulo' in p for p in rel2['problemas']))

    def test_qa_planos_true_cobra_legado(self):
        r = copy.deepcopy(_bom()); r['id'] = 'ei-010-optin'
        for c in r['cenas']:
            for k in Q.CAMPOS:
                del c[k]
        self.assertTrue(Q.validar(r)['aprovado'])       # legado: silêncio
        r['qa_planos'] = True
        self.assertFalse(Q.validar(r)['aprovado'])      # opt-in: cobra


if __name__ == '__main__':
    unittest.main()
