# Margem de Lucro e Precificação em Supermercado

**Projeto Integrado — UNIFEOB · Análise e Desenvolvimento de Sistemas (EaD) · Módulo Modelagem de Dados · 4º trimestre de 2026**

Banco de dados relacional (modelos conceitual, lógico e físico) e dashboard de Business Intelligence em Power BI para acompanhar **margem de lucro, custo, preço e promoções** de um supermercado.

- **Aluno(s):**  Francisco Xavier Novais — RA 26002258
- **Orientadora:** Profa. Mariangela Martimbianco Santos
- **Empresa beneficiada:** Supermercado perola da Mantiqueira Ltda — CNPJ 07587624/00001-04
- **ODS:** 8 — Trabalho decente e crescimento econômico
- **Vídeo (máx. 10 min):** [link]

## Estrutura do repositório

```
├── README.md
├── docs/
│   ├── relatorio-tecnico.md / .docx     Relatório Técnico de especificação
│   ├── roteiro-video.md                 Roteiro sugerido para o vídeo de 10 min
│   └── img/                             Modelo conceitual e DER lógico (PNG)
├── database/
│   ├── 01_schema.sql                    Modelo FÍSICO (DDL, constraints, índices)
│   ├── 02_views.sql                     Views analíticas (margem, custo, promoções, preço sugerido)
│   ├── 03_carga_dados.sql               Carga dos CSV (psql \copy)
│   ├── 04_consultas_kpi.sql             Consultas de validação dos KPIs
│   ├── data/                            CSV das 11 tabelas
│   └── modelos/                         Fontes Graphviz (.dot) dos diagramas
├── powerbi/
│   ├── README.md                        Passo a passo para montar o dashboard
│   ├── consultas_power_query.m          Importação dos CSV (Power Query)
│   ├── medidas.dax                      Calendário + 41 medidas DAX
│   ├── tema_margem_precificacao.json    Tema de cores
│   └── dashboard_margem_precificacao.pbix   (salvar aqui após montar)
└── tools/
    ├── gerar_dados.py                   Gera dados SIMULADOS (reprodutível, seed fixa)
    └── gerar_diagramas.py               Gera os diagramas (Graphviz)
```

## Como executar o banco (PostgreSQL 14+)

A partir da **raiz** do repositório:

```bash
createdb supermercado_pi
psql -d supermercado_pi -v ON_ERROR_STOP=1 -f database/01_schema.sql
psql -d supermercado_pi -v ON_ERROR_STOP=1 -f database/02_views.sql
psql -d supermercado_pi -v ON_ERROR_STOP=1 -f database/03_carga_dados.sql
psql -d supermercado_pi -f database/04_consultas_kpi.sql
```

No final do `03_carga_dados.sql`, a conferência deve listar: categoria 8 · fornecedor 10 · produto 55 · compra 1.302 · item_compra 1.785 · historico_preco 361 · promocao 9 · promocao_produto 41 · forma_pagamento 5 · venda 4.416 · item_venda 20.471.

## Sobre os dados

Os CSV deste repositório são **dados simulados** (`tools/gerar_dados.py`), criados para demonstrar o modelo e o dashboard. Para usar dados reais do supermercado, exporte as mesmas colunas e substitua os arquivos de `database/data/` (dicionário de dados no relatório técnico).

## Modelo de dados

![DER lógico](docs/img/der_logico.png)

## Checklist de entrega (AVA)

- [x] Repositório público no GitHub (este)
- [x] Relatório Técnico (`docs/`)
- [x] Modelos Conceitual, Lógico e Físico (`docs/img/`, `database/`)
- [x] Arquivo `.pbix` (`powerbi/`)
- [x] Link do vídeo (até 10 min)
- [x] Documento de consentimento da empresa assinado
- [x] Comprovante de Inscrição e Situação Cadastral (CNPJ ATIVO)
- [x] Relatório de Extensão preenchido na Intranet
