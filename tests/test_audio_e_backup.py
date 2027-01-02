"""Fase 0: pico de áudio (0.6, EI-005/EI-021) e backup de MP4 (0.7)."""
import hashlib
import importlib.util
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[1]
try:
    from ei.producao import montagem as M
    TEM = True
except ImportError:
    TEM = False

_spec = importlib.util.spec_from_file_location('backup_mp4', RAIZ / 'scripts' / 'backup_mp4.py')
backup = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(backup)


@unittest.skipUnless(TEM, 'requirements-producao.txt não instalado')
class TestFiltroAudio(unittest.TestCase):
    def test_duas_passadas_tp_mais_baixo_e_limiter_a_48k(self):
        medido = {'input_i': '-18.97', 'input_tp': '-0.43', 'input_lra': '4.50',
                  'input_thresh': '-29.72', 'target_offset': '1.15'}
        falso = mock.Mock(stderr='[Parsed_loudnorm_0]\n' + json.dumps(medido))
        with mock.patch.object(M.subprocess, 'run', return_value=falso) as run:
            filtro, info = M.filtro_audio('audio_mix.wav', ff='ffmpeg')
        self.assertIn('loudnorm=I=-15:TP=-3:LRA=11:print_format=json', run.call_args[0][0][-4])
        for trecho in ('measured_I=-18.97', 'measured_TP=-0.43', 'measured_thresh=-29.72',
                       'offset=1.15', 'linear=true', 'TP=-3'):
            self.assertIn(trecho, filtro)
        # limiter depois do resample para 48 kHz: segura o overshoot do AAC na taxa final
        self.assertLess(filtro.index('aresample=48000'), filtro.index('alimiter=limit=0.63'))
        self.assertEqual(info, {'alvo_lufs': -15, 'alvo_pico_dbtp': -3,
                                'mix_lufs': -18.97, 'mix_pico_dbtp': -0.43})

    def test_medicao_ilegivel_falha_em_vez_de_renderizar_errado(self):
        with mock.patch.object(M.subprocess, 'run', return_value=mock.Mock(stderr='sem json')):
            with self.assertRaises(RuntimeError):
                M.filtro_audio('audio_mix.wav', ff='ffmpeg')


@unittest.skipUnless(TEM and shutil.which('ffmpeg'), 'ffmpeg ou requirements-producao.txt ausente')
class TestSegurarPico(unittest.TestCase):
    def gerar(self, d, volume):
        wav, mp4 = Path(d) / 'a.wav', Path(d) / 'v.mp4'
        ff = shutil.which('ffmpeg')
        subprocess.run([ff, '-y', '-v', 'error', '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000:duration=3.5', '-ac', '2', str(wav)], check=True)
        # o seno do FFmpeg sai a -18 dBFS: o volume leva o pico até acima do teto
        subprocess.run([ff, '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc=size=90x160:rate=30:duration=3', '-i', str(wav), '-af', f'volume={volume}dB',
                        '-bf', '0', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-use_editlist', '0', '-shortest', str(mp4)], check=True)
        return wav, mp4, ff

    def quadros(self, mp4):
        return subprocess.run(['ffmpeg', '-v', 'error', '-i', str(mp4), '-map', '0:v', '-f', 'md5', '-'], capture_output=True, text=True, check=True).stdout

    def test_acima_do_teto_baixa_so_o_audio(self):
        with tempfile.TemporaryDirectory() as d:
            wav, mp4, ff = self.gerar(d, 20)
            antes = self.quadros(mp4)
            self.assertGreater(M.medir(mp4)['pico_dbtp'], M.PICO_MAX)
            self.assertLess(M.segurar_pico(mp4, wav, 'volume=20dB', ff), 0)
            self.assertLessEqual(M.medir(mp4)['pico_dbtp'], M.PICO_MAX)
            self.assertEqual(self.quadros(mp4), antes)
            s = M.sondar(mp4)
            self.assertLessEqual(abs(s['duracao_video_s'] - s['duracao_audio_s']), 1.5 / M.FPS)

    def test_dentro_do_teto_nao_toca_no_arquivo(self):
        with tempfile.TemporaryDirectory() as d:
            wav, mp4, ff = self.gerar(d, 10)
            antes = mp4.read_bytes()
            self.assertEqual(M.segurar_pico(mp4, wav, 'volume=10dB', ff), 0)
            self.assertEqual(mp4.read_bytes(), antes)


class TestBackupMp4(unittest.TestCase):
    def cenario(self, d):
        d = Path(d)
        saida, destino = d / 'saida', d / 'backup'
        estoque = {}
        for i, aprovado in (('ei-005-x', True), ('ei-021-y', True), ('ei-999-z', False)):
            p = saida / i
            p.mkdir(parents=True)
            (p / f'{i}.mp4').write_bytes(f'mp4-{i}'.encode())
            (p / 'relatorio.json').write_text('{}', encoding='utf-8')
            estoque[i] = {'aprovado': aprovado, 'sha256': hashlib.sha256(f'mp4-{i}'.encode()).hexdigest(),
                          'em': '2026-12-27T00:00:00Z', 'execucao': '1', 'artefato': 'estoque-1'}
        homs = {'ei-005-x': {'sha256': estoque['ei-005-x']['sha256']}}
        return saida, destino, estoque, homs

    def test_copia_aprovados_com_manifesto_e_confere(self):
        with tempfile.TemporaryDirectory() as d:
            saida, destino, estoque, homs = self.cenario(d)
            r = backup.copiar(saida, destino, estoque, homs, agora='2026-12-27T01:00:00Z')
            self.assertEqual(r['copiados'], ['ei-005-x', 'ei-021-y'])
            self.assertEqual(r['erros'], [])
            man = json.loads((destino / 'manifesto-backup.json').read_text(encoding='utf-8'))
            self.assertTrue(man['arquivos']['ei-005-x']['homologado'])
            self.assertFalse(man['arquivos']['ei-021-y']['homologado'])
            self.assertNotIn('ei-999-z', man['arquivos'])
            self.assertEqual(backup.conferir(destino), [])
            # idempotente: segunda cópia não duplica nem erra
            r2 = backup.copiar(saida, destino, estoque, homs)
            self.assertEqual((r2['copiados'], r2['ja_tinha']), ([], ['ei-005-x', 'ei-021-y']))

    def test_somente_homologados(self):
        with tempfile.TemporaryDirectory() as d:
            saida, destino, estoque, homs = self.cenario(d)
            r = backup.copiar(saida, destino, estoque, homs, somente_homologados=True)
            self.assertEqual(r['copiados'], ['ei-005-x'])

    def test_hash_divergente_nao_copia_e_adulteracao_e_detectada(self):
        with tempfile.TemporaryDirectory() as d:
            saida, destino, estoque, homs = self.cenario(d)
            estoque['ei-021-y']['sha256'] = '0' * 64
            r = backup.copiar(saida, destino, estoque, homs)
            self.assertEqual(r['copiados'], ['ei-005-x'])
            self.assertEqual(len(r['erros']), 1)
            alvo = next(destino.glob('ei-005-x-*.mp4'))
            alvo.write_bytes(b'adulterado')
            self.assertEqual(len(backup.conferir(destino)), 1)

    def test_aprovado_ausente_na_saida_e_ignorado_sem_erro(self):
        with tempfile.TemporaryDirectory() as d:
            saida, destino, estoque, homs = self.cenario(d)
            estoque['ei-001-a'] = {'aprovado': True, 'sha256': 'a' * 64}
            r = backup.copiar(saida, destino, estoque, homs)
            self.assertEqual(r['ausentes_na_saida'], ['ei-001-a'])
            self.assertEqual(r['erros'], [])


if __name__ == '__main__':
    unittest.main()
