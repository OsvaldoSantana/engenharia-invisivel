"""Portão obrigatório para uma voz nova entrar na produção. Falta de dado reprova; a voz atual (Piper faber) segue valendo."""
FRASES_MIN, TERMOS_MIN, SEMELHANCA_MAX, FOLGA_CER = 50, 20, 0.90, 0.02


def avaliar(r):
    """Recebe o relatório da candidata e devolve os motivos de reprovação (vazio = aprovada)."""
    def n(k):
        v = r.get(k)
        return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None
    cer, ref, sem = n('cer'), n('cer_faber'), n('semelhanca_max')
    regras = {
        'sem direito de uso registrado para a base (consentida, licenciada ou sintética)': bool(r.get('direitos')),
        f'menos de {FRASES_MIN} frases avaliadas': (n('frases') or 0) >= FRASES_MIN,
        'frases repetidas do treino': r.get('frases_ineditas') is True,
        f'menos de {TERMOS_MIN} termos técnicos': (n('termos_tecnicos') or 0) >= TERMOS_MIN,
        'erro de transcrição acima do da faber': cer is not None and ref is not None and cer <= ref + FOLGA_CER,
        f'pior semelhança com pessoa real não medida ou a partir de {SEMELHANCA_MAX}': sem is not None and sem < SEMELHANCA_MAX,
        'sem teste cego': r.get('teste_cego') is True,
        'sem hash do modelo': len(r.get('sha256') or '') == 64,
    }
    return [motivo for motivo, ok in regras.items() if not ok]
