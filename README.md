# Engenharia Invisível — EI-00

**Estado (12/12/2026):** gestão assumida pelo Claude. EI-00 a EI-08 integrados (362 testes). Meta atual: primeiro Short publicado sozinho pelo GitHub Actions — ver [plano v0.2](docs/IMPLEMENTATION_PLAN.md), [termo v0.2](docs/PROJECT_CHARTER.md), [auditoria](docs/AUDITORIA_2026-12-12.md) e [regras](CLAUDE.md).

## Começar

Python 3.12 é a referência de implantação; validação inicial realizada em Python 3.13 (Linux). Não requer GPU nem credenciais. A instalação das dependências pode exigir internet; os testes não chamam APIs, não renderizam nem publicam mídia.

Windows PowerShell (não é necessário ativar a venv):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/check.py
```

Linux:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/check.py
```

`check.py` valida schemas, fixture da fatia vertical, política inicial e executa testes. Resultados da homologação local: `docs/ACCEPTANCE_REPORT.md`. O arquivo `.github/workflows/ei00.yml` oferece CI manual, somente leitura, sem segredos de produção; não foi executado remotamente.

## Documentos normativos

- [Premissas e escopo](docs/PROJECT_CHARTER.md)
- [Arquitetura](docs/ARCHITECTURE.md) e [ADRs](docs/adr/0001-baseline.md)
- [Fluxos de trabalho](docs/WORKFLOWS.md)
- [Contratos de dados](docs/DATA_CONTRACTS.md)
- [Radar, pesquisa e narrativa](docs/EDITORIAL_SPEC.md)
- [Direção e renderização](docs/RENDER_SPEC.md)
- [Experimentos e aprendizagem](docs/EXPERIMENT_PROTOCOL.md)
- [Governança de dados](docs/DATA_GOVERNANCE.md)
- [Orçamento](docs/BUDGET_POLICY.md)
- [EAP e planejamento](docs/IMPLEMENTATION_PLAN.md)
- [Riscos](docs/RISK_REGISTER.md)
- [Aceite](docs/ACCEPTANCE_TESTS.md)

## Limites desta entrega

O código valida contratos, transições e regras de autorização **sem executar efeitos externos**. Não implementa ainda fila persistente, banco produtivo, publicação, coleta, geração de roteiro ou produção audiovisual. O microbenchmark EI-P0 anterior está preservado em `evidence/ei-p0/`, não homologado para o Dell. As fixtures são sintéticas; não são evidência de mercado nem conteúdo aprovado.

## Repositório remoto

Criar um repositório **privado e vazio** chamado `engenharia-invisivel` na conta pessoal autorizada, sem README/licença/gitignore iniciais. Na pasta que contém o bundle baixado, clonar e conferir o histórico. Depois de criar e verificar o destino privado, substituir o remote `origin` (que inicialmente aponta para o bundle):

```sh
git clone -b main engenharia-invisivel-ei00.bundle engenharia-invisivel
cd engenharia-invisivel
git remote set-url origin https://github.com/OsvaldoSantana/engenharia-invisivel.git
git remote -v
git push -u origin main
git push origin ei-00-v0.1.0
```

Não copiar tokens, dados ou código da Tronqueira. Não publicar o projeto como público. A conexão de GitHub utilizada nesta etapa não oferece criação de repositórios. O bundle não contém credenciais nem configuração de remote; o clone local cria origin apontando para o arquivo. As regras de direitos sobre código/ativos e eventual licença de distribuição permanecem pendentes de decisão; não foi atribuída licença aberta ao empreendimento.
