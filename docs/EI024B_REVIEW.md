# EI-02.4b - Originalidade: revisão preliminar e homologação parcial

## Evidência e limites

Base testada: árvore `cc22aca2c19898e5645124579238ae3d6279dc72` do PR #6. Em 2026-12-07, PR #6 estava aberto e sem revisão independente. Este incremento não declara aprovação QG-01, não altera disposições do radar, não treina modelos e não permite produção/publicação. A revisão abaixo é do implementador, não dois anotadores independentes. Nenhum gasto externo.

## Parecer preliminar dos cinco pares do acervo

Os IDs R01-R05 correspondem à ordem determinística de `corpus()`; a revisão se refere ao screen SHA-256 `ed8d62410a1bd26106a351658fa54e8a8ca44b1999ceba0e4d60557e6143fd3a`. Não usar a conclusão como liberação automática.

| Par | Pautas | Parecer preliminar | Motivo |
|---|---|---|---|
| R01 | Onda de choque / aceleração de objeto em rotação | Distintas | Propagação supersônica e direção da aceleração centrípeta são descobertas diferentes; sobreposição de palavras. |
| R02 | Aceleração da água em tubo estreito / gelo flutuante | Distintas | Continuidade em escoamento sob hipóteses adequadas e diferença de densidade sólido-líquido. |
| R03 | Equilíbrio de gangorra / reações nos apoios de viga | Distintas, relacionadas | Momentos equilibrados em uma gangorra e distribuição das reações de apoio; mesmo fundamento de equilíbrio, descobertas distintas. |
| R04 | Reflexões em diamante lapidado / luz em fibra óptica | Distintas, relacionadas | Efeito da geometria de lapidação sobre reflexões versus confinamento e propagação na fibra; não são a mesma entrega. |
| R05 | Contagem de tempo em relógio de quartzo / flutuação de navio | Distintas | Oscilação e divisão de frequência versus empuxo. |

Três alertas lexicais parecem falsos positivos; dois foram cautelosamente sinalizados pelo mesmo fenômeno. Os dez candidatos continuam em revisão. Rótulos e explicações exigem verificação independente. Não ajustar os aliases com base nesses cinco casos e chamar o resultado de teste independente.

## Benchmark adicional executado

TF-IDF de caracteres 3-5, vocabulário/IDF ajustados exclusivamente às perguntas dev, similaridade cosseno, grade 0,05-0,95, calibração por F1 dev e desempate por recall e limiar maior. O modelo compara perguntas apenas; o híbrido conceitual recebe também campos curados. As 48 duplas construídas continuam sujeitas a viés autoral. Teste de 24 pares: limiar 0,05, TP=12 FP=12 FN=0 TN=0, precisão 50%, recall 100%, F1 66,7%; portanto não é um challenger produtivo. Scikit-learn 1.8.0, Linux/Python 3.13.5; tempo único medido 0,902 s incluindo importação/ajuste/avaliação. Não equivale a inferência neural. Não trocar política de triagem.

## Modelo neural candidato e portão de aquisição

Candidato: intfloat/multilingual-e5-small (MIT, 384 dimensões, 12 camadas; prefixo `query: ` para similaridade simétrica). Alternativa: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 (Apache-2.0, 384 dimensões). Fontes consultadas: https://huggingface.co/intfloat/multilingual-e5-small e https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 . Não houve download: tentativa de consulta ao Hugging Face falhou por DNS; cache de pesos indisponível, transformers ausente. Portanto latência/RAM/qualidade neural não medidas.

`scripts/benchmark_embeddings.py` recebe um diretório local de arquivos planos inertes e manifest JSON `{model_id, revision, files}` (revision SHA Git de 40 hex; files mapa nome->SHA256 de todos os arquivos). Exige config.json, tokenizer_config.json, tokenizer.json ou sentencepiece.bpe.model, model.safetensors; sem pickle, Python, symlink ou arquivos não declarados. Um operador autorizado deve obter os arquivos da revisão escolhida, validar licença/origem, registrar hashes de uma fonte confiável e instalar torch, transformers, psutil e dependências do tokenizer em ambiente separado. Hash atesta igualdade, não autenticidade; não gerar manifesto de arquivos não confiáveis e chamá-lo de homologação. Não versionar pesos ou credenciais. A inferência força offline/local_files_only, trust_remote_code=False e safetensors; CPU, até 4 threads, batch 8, mean pooling mascarado e normalização L2. Mede carga, codificação e pico amostrado RSS a 20 ms, não VRAM nem pico exato de todo processo. Mesma avaliação dev/test e erros; pontua cinco casos reais sem rótulo automático. Executar apenas após autorização de uso da máquina e do ambiente. Dependências opcionais não entram no núcleo.

```powershell
$env:PYTHONPATH = 'src'
python -m ei.dedup_review --as-of 2026-12-07 --output-dir logs/ei024b-review
# Acrescentar --tfidf somente em ambiente com scikit-learn instalado.
python scripts/benchmark_embeddings.py --model-dir cache/e5-approved --manifest cache/e5-manifest.json --as-of 2026-12-07 --report logs/ei024b-e5.json
```

## Protocolo independente

Gerar 53 cartões (48 variantes + 5 pares reais) com ordem e lado aleatorizados; kit SHA-256 `7fdf83dd311289c9e5e737f8ea6ad264c121dd41046b68eb439bc63d4a467ed6` para seed 2402. Enviar somente blind-kit.json e response-template.json a dois revisores sem acesso aos rótulos, scores, splits, parecer preliminar ou private-mapping.json. Julgar equivalência da descoberta central, não semelhança de tema; usar equivalent/distinct/uncertain. Respostas completas com IDs pseudônimos distintos e hash do kit. `compare_reviews` valida cobertura/hash, calcula acordo e Cohen kappa (nulo quando indefinido), encaminha divergências e incertezas para adjudicação. Não autentica identidade nem garante independência; registrar condições e decisão de terceiro revisor fora do código. Não publicar respostas no Git sem autorização. Nenhuma resposta recebida. Protocolo ainda não fecha avaliação prospectiva de famílias novas.

## Aceite

136/136 testes locais (129 anteriores + 7); testes de manifest usam arquivos sintéticos, não pesos. O teste opcional de TF-IDF executou, não foi pulado. O runner neural e seus tempos permanecem não homologados. Revisão independente, Windows/Python 3.12, CI, aquisição autorizada e benchmark neural permanecem pendentes. Próximo: EI-02.5a - seleção editorial conservadora e trilha de decisão sem promover demanda desconhecida; paralelo à conclusão dos portões de originalidade.
