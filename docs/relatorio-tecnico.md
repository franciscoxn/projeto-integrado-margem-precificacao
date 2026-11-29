---
title: "Margem de Lucro e Precificação em Supermercado: modelagem de dados e dashboard de Business Intelligence"
subtitle: "Relatório Técnico — Projeto Integrado, Análise e Desenvolvimento de Sistemas (EaD) — Módulo Modelagem de Dados — 4º trimestre de 2026"
author: "[Nome completo do(s) aluno(s)] — RA [00000000]"
date: "São João da Boa Vista, SP — Novembro de 2026"
lang: pt-BR
---

**Instituição:** UNIFEOB — Centro Universitário da Fundação de Ensino Octávio Bastos, Escola de Negócios e Tecnologia EaD\
**Orientadora:** Profa. Mariangela Martimbianco Santos\
**Empresa beneficiada:** [Nome do supermercado] — CNPJ [00.000.000/0000-00] — [Cidade/UF]\
**Repositório:** [link do GitHub]

> **Antes de entregar:** substitua todos os trechos entre colchetes `[ ]` e leia a seção 9 (Origem dos dados), que precisa refletir a realidade do seu trabalho.

# 1. Introdução

No varejo alimentar, a margem de lucro de cada produto é o resultado de dois movimentos que raramente são acompanhados juntos: o **custo de reposição**, que muda a cada compra, e o **preço de venda**, que o supermercado reajusta com menos frequência e, muitas vezes, por percepção. Promoções e produtos de alto giro ("iscas") agravam a situação, pois reduzem a margem justamente onde há maior volume.

Este projeto propõe e implementa uma solução de **Business Intelligence** para o apoio à decisão de preços de um supermercado: um banco de dados relacional modelado nos níveis conceitual, lógico e físico, scripts SQL, uma camada analítica (views) e um dashboard interativo no **Power BI** com indicadores de desempenho (KPIs) de margem, precificação, custos de fornecedores e efeito de promoções.

# 2. Empresa beneficiada e contexto

O beneficiário é o supermercado **[Nome do supermercado]**, empresa ativa no CNPJ, localizada em [cidade/UF], com [descrever porte: nº de funcionários, nº de caixas, nº aproximado de itens]. O consentimento formal da empresa (documento assinado) e o Comprovante de Inscrição e de Situação Cadastral acompanham a entrega no AVA, conforme exigido pelo manual do Projeto Integrado.

**Situação atual (preencher conforme levantamento com o gestor):** [como os preços são definidos hoje, quais planilhas/sistemas existem, quem decide reajustes, com que frequência o custo é revisado].

# 3. Problema, justificativa e objetivos

**Problema.** O gestor não possui uma visão consolidada que responda, com rapidez e com base em dados: *quais produtos estão vendendo abaixo da margem desejada? O custo subiu e o preço acompanhou? Qual fornecedor entrega o menor custo? As promoções estão compensando?*

**Justificativa.** Pequenas diferenças de margem em produtos de grande volume têm efeito relevante no resultado do mês. Estruturar os dados de compras, preços e vendas num modelo relacional consistente permite medir a margem de forma confiável e transformar dados brutos em informação visual para decisão.

**Objetivo geral.** Modelar e implementar um banco de dados e um dashboard de BI que monitorem a margem de lucro e apoiem a política de preços do supermercado.

**Objetivos específicos**

1. Levantar requisitos e regras de negócio de compras, precificação, promoções e vendas.
2. Elaborar os modelos **conceitual, lógico e físico** do banco de dados, com entidades, atributos, relacionamentos e chaves primárias/estrangeiras.
3. Implementar o banco em PostgreSQL com restrições de integridade, índices e views analíticas.
4. Integrar e tratar os dados no Power BI (Power Query) e construir o modelo semântico.
5. Desenvolver medidas DAX e dashboards interativos com KPIs de margem, preço, custo e promoções.

# 4. Objetivos de Desenvolvimento Sustentável (ODS)

O projeto se vincula ao **ODS 8 — Trabalho decente e crescimento econômico**, em especial às metas de elevar a produtividade por meio da modernização tecnológica e da inovação (meta 8.2) e de apoiar o crescimento de micro, pequenas e médias empresas (meta 8.3). Ao dar ao pequeno e médio varejista uma ferramenta de gestão baseada em dados, o trabalho contribui para a sustentabilidade financeira do negócio local e para a manutenção de empregos. *(Confirme o texto oficial das metas em [brasil.un.org/pt-br/sdgs/8](https://brasil.un.org/pt-br/sdgs/8) e use a mesma redação no Relatório de Extensão.)*

# 5. Requisitos e regras de negócio

## 5.1 Requisitos funcionais (do ponto de vista do dado)

| Código | Requisito |
|---|---|
| RF01 | Registrar produtos, categorias e fornecedores |
| RF02 | Registrar compras (notas) e seus itens com quantidade e custo unitário |
| RF03 | Manter o **histórico de preços de venda** de cada produto, com vigência |
| RF04 | Registrar promoções (percentual, período e produtos abrangidos) |
| RF05 | Registrar vendas e itens vendidos, com forma de pagamento |
| RF06 | Guardar, em cada item vendido, o preço de tabela, o desconto e o custo vigentes na data da venda |
| RF07 | Calcular receita, CMV, lucro bruto e margem por produto, categoria, período, fornecedor e promoção |
| RF08 | Comparar a margem real com a **meta de margem da categoria** e sugerir o preço que atinge a meta |

## 5.2 Regras de negócio

- **RN01** — Cada categoria possui uma meta de margem bruta (%).
- **RN02** — Um produto pertence a uma única categoria e tem SKU único.
- **RN03** — Um produto tem, no máximo, **um preço vigente** (`data_fim` nula); os anteriores ficam no histórico.
- **RN04** — O custo de um produto é o custo da **última compra** realizada até a data da venda (custo de reposição).
- **RN05** — O desconto de promoção só existe quando o item aponta para uma promoção; sem promoção, o desconto é zero.
- **RN06** — Um produto aparece no máximo uma vez por venda e por nota de compra.
- **RN07** — Margem bruta % = (Receita líquida − CMV) ÷ Receita líquida.
- **RN08** — Preço sugerido = custo de reposição ÷ (1 − meta de margem).

# 6. Indicadores de desempenho (KPIs)

| KPI | Fórmula | Interpretação / decisão |
|---|---|---|
| Receita líquida | Σ qtd × (preço de tabela − desconto) | Faturamento efetivo |
| CMV | Σ qtd × custo unitário | Custo da mercadoria vendida |
| Lucro bruto | Receita líquida − CMV | Resultado antes das despesas |
| **Margem bruta %** | Lucro bruto ÷ Receita líquida | Principal indicador de saúde do preço |
| Markup % | Lucro bruto ÷ CMV | Apoio à formação de preço |
| **Meta de margem %** (ponderada) | Média das metas por categoria, ponderada pela receita | Referência de comparação |
| **Gap vs meta (p.p.)** | Margem real − meta | Onde agir primeiro |
| Produtos abaixo da meta / com margem negativa | Contagem por margem do produto | Lista de revisão de preços |
| **Preço sugerido pela meta** | Custo de reposição ÷ (1 − meta) | Preço que recupera a margem alvo |
| Ajuste de preço necessário (R$ e %) | Preço sugerido − preço praticado | Tamanho do reajuste |
| Reajustes de preço | Nº de mudanças de preço no período | Frequência de atualização |
| Custo médio de compra | Σ qtd × custo ÷ Σ qtd | Evolução do custo |
| Variação de custo (mês a mês e vs jan/26) | Δ% do custo médio | Pressão inflacionária |
| Economia potencial por fornecedor | (Custo médio − menor custo) × qtd | Negociação / troca de fornecedor |
| Desconto concedido e % da receita em promoção | Σ qtd × desconto | Custo das promoções |
| Impacto da promoção na margem (p.p.) | Margem em promoção − margem sem promoção | Vale a pena promover? |
| Ticket médio e nº de vendas | Receita líquida ÷ nº de vendas | Contexto de volume |

# 7. Modelagem de dados

## 7.1 Modelo conceitual

O modelo conceitual representa o negócio sem se prender a decisões de implementação. As entidades são **Categoria, Fornecedor, Produto, Compra, Histórico de Preço, Promoção, Venda e Forma de Pagamento**. Dois relacionamentos possuem atributos próprios e cardinalidade N:N:

- **adquire** (Compra × Produto): quantidade e custo unitário;
- **registra** (Venda × Produto, com Promoção opcional): quantidade, preço de tabela, desconto e custo unitário — um relacionamento ternário em que a promoção é opcional (0..1).

![Modelo conceitual (notação de Chen simplificada)](img/modelo_conceitual.png)

| Relacionamento | Cardinalidade | Observação |
|---|---|---|
| Produto **pertence a** Categoria | N:1 | Toda categoria define a meta de margem |
| Fornecedor **fornece** Compra | 1:N | Cada nota é de um único fornecedor |
| Compra **adquire** Produto | N:N | Atributos: quantidade, custo unitário |
| Produto **possui** Histórico de Preço | 1:N | Preços com período de vigência |
| Promoção **abrange** Produto | N:N | Um produto pode participar de várias promoções |
| Venda **registra** Produto (Promoção 0..1) | N:N | Atributos: quantidade, preço, desconto, custo |
| Venda **é paga com** Forma de Pagamento | N:1 | Um meio de pagamento por venda |

## 7.2 Modelo lógico

O modelo lógico transforma o conceitual em tabelas relacionais. Os relacionamentos N:N tornaram-se **tabelas associativas**: `item_compra`, `item_venda` (com atributos próprios) e `promocao_produto` (apenas as duas chaves, com chave primária composta). O diagrama abaixo mostra tabelas, chaves primárias (PK), chaves estrangeiras (FK) e a notação pé-de-galinha (a bolinha indica participação opcional).

![DER lógico](img/der_logico.png)

**Normalização.** O modelo está em **3ª forma normal**: todos os atributos são atômicos (1FN); em tabelas com chave composta natural (`promocao_produto`) não há dependência parcial (2FN); e não há dependências transitivas — por exemplo, o nome da categoria e sua meta ficam em `categoria`, não em `produto` (3FN). O total da venda **não é armazenado**; é calculado a partir dos itens, evitando redundância.

**Desnormalização controlada.** Os campos `preco_unitario_tabela` e `custo_unitario` em `item_venda` repetem informações que existem em `historico_preco` e `item_compra`. Isso foi feito de propósito: preços e custos mudam ao longo do tempo, e a margem de uma venda passada precisa permanecer a **margem real daquele momento**. Sem essa cópia, recalcular o histórico a partir dos cadastros atuais distorceria os indicadores.

### Dicionário de dados

**categoria** — metas de margem por grupo de produtos

| Coluna | Tipo | Chave | Descrição |
|---|---|---|---|
| id_categoria | INTEGER | PK | Identificador |
| nome | VARCHAR(60) | UQ | Nome da categoria |
| margem_meta_pct | NUMERIC(5,2) | | Meta de margem bruta (%), de 0 a menos de 100 |

**fornecedor**

| Coluna | Tipo | Chave | Descrição |
|---|---|---|---|
| id_fornecedor | INTEGER | PK | Identificador |
| razao_social | VARCHAR(120) | | Razão social |
| cnpj | VARCHAR(18) | UQ | CNPJ do fornecedor |
| cidade, uf | VARCHAR(60), CHAR(2) | | Localização |
| ativo | BOOLEAN | | Fornecedor ativo |

**produto**

| Coluna | Tipo | Chave | Descrição |
|---|---|---|---|
| id_produto | INTEGER | PK | Identificador |
| id_categoria | INTEGER | FK → categoria | Categoria do produto |
| sku | VARCHAR(20) | UQ | Código interno |
| nome | VARCHAR(120) | | Descrição |
| unidade_medida | VARCHAR(5) | | `un` ou `kg` (CHECK) |
| ativo, data_cadastro | BOOLEAN, DATE | | Situação e data de cadastro |

**compra** / **item_compra** — origem do custo

| Coluna | Tipo | Chave | Descrição |
|---|---|---|---|
| compra.id_compra | INTEGER | PK | Identificador da nota |
| compra.id_fornecedor | INTEGER | FK → fornecedor | Fornecedor da nota |
| compra.numero_nota | VARCHAR(20) | UQ com fornecedor | Número da nota fiscal |
| compra.data_compra | DATE | | Data da compra |
| item_compra.id_item_compra | INTEGER | PK | Identificador |
| item_compra.id_compra | INTEGER | FK → compra | Nota (exclusão em cascata) |
| item_compra.id_produto | INTEGER | FK → produto | Produto comprado (UQ com a nota) |
| item_compra.quantidade | NUMERIC(10,3) | | Quantidade (> 0) |
| item_compra.custo_unitario | NUMERIC(12,2) | | Custo por unidade (> 0) |

**historico_preco** — preço de venda com vigência

| Coluna | Tipo | Chave | Descrição |
|---|---|---|---|
| id_historico_preco | INTEGER | PK | Identificador |
| id_produto | INTEGER | FK → produto | Produto |
| preco_venda | NUMERIC(12,2) | | Preço de tabela (> 0) |
| data_inicio | DATE | UQ com produto | Início da vigência |
| data_fim | DATE | | Fim da vigência; **nula = preço vigente** (índice único parcial garante um por produto) |
| motivo | VARCHAR(40) | | Preço inicial, reajuste de custo, alinhamento com concorrência |

**promocao** / **promocao_produto**

| Coluna | Tipo | Chave | Descrição |
|---|---|---|---|
| promocao.id_promocao | INTEGER | PK | Identificador |
| promocao.nome | VARCHAR(80) | | Nome da campanha |
| promocao.percentual_desconto | NUMERIC(5,2) | | Desconto (0 a 100) |
| promocao.data_inicio, data_fim | DATE | | Período (fim ≥ início) |
| promocao_produto.id_promocao | INTEGER | PK, FK | Promoção |
| promocao_produto.id_produto | INTEGER | PK, FK | Produto abrangido |

**forma_pagamento** / **venda** / **item_venda** — origem da receita

| Coluna | Tipo | Chave | Descrição |
|---|---|---|---|
| forma_pagamento.id_forma_pagamento | INTEGER | PK | Identificador |
| forma_pagamento.descricao | VARCHAR(40) | UQ | Dinheiro, Pix, débito, crédito, vale |
| venda.id_venda | INTEGER | PK | Identificador (cupom) |
| venda.id_forma_pagamento | INTEGER | FK → forma_pagamento | Meio de pagamento |
| venda.data_hora | TIMESTAMP | | Data e hora da venda |
| item_venda.id_item_venda | INTEGER | PK | Identificador |
| item_venda.id_venda | INTEGER | FK → venda | Venda (exclusão em cascata) |
| item_venda.id_produto | INTEGER | FK → produto | Produto vendido (UQ com a venda) |
| item_venda.id_promocao | INTEGER | FK → promocao (opcional) | Promoção aplicada |
| item_venda.quantidade | NUMERIC(10,3) | | Quantidade (> 0) |
| item_venda.preco_unitario_tabela | NUMERIC(12,2) | | Preço de tabela na data |
| item_venda.desconto_unitario | NUMERIC(12,2) | | Desconto por unidade (0 ≤ desc < preço; só > 0 com promoção) |
| item_venda.custo_unitario | NUMERIC(12,2) | | Custo da última compra até a data (RN04) |

## 7.3 Modelo físico

O modelo físico foi implementado em **PostgreSQL 14+**, no esquema `supermercado`. Os scripts estão na pasta `database/`:

| Arquivo | Conteúdo |
|---|---|
| `01_schema.sql` | `CREATE TABLE` de 11 tabelas, chaves primárias/estrangeiras, `UNIQUE`, `CHECK`, índices |
| `02_views.sql` | 5 views analíticas (item de venda com margem, margem por produto/mês, custo por fornecedor, impacto de promoções, preço sugerido) |
| `03_carga_dados.sql` | Carga dos CSV com `\copy`, ajuste das sequências e conferência de contagens |
| `04_consultas_kpi.sql` | 10 consultas que validam os KPIs do dashboard |

Decisões de implementação:

- **Chaves:** `INTEGER GENERATED BY DEFAULT AS IDENTITY` (permite carregar IDs existentes e continuar a sequência depois).
- **Tipos monetários e de quantidade:** `NUMERIC` (nunca `FLOAT`, para não acumular erro de arredondamento); quantidades com 3 casas para itens vendidos por peso.
- **Integridade:** chaves estrangeiras em todos os relacionamentos; `CHECK` para valores positivos, datas coerentes, percentuais e a regra de que desconto só existe com promoção; índice único parcial que garante **um único preço vigente** por produto.
- **Desempenho:** índices nas chaves estrangeiras mais consultadas e em datas (`venda.data_hora`, `compra.data_compra`).
- **Camada analítica:** as regras de cálculo (receita, CMV, margem) ficam nas views, evitando repetir lógica em cada consulta.

# 8. Dashboard em Power BI

**Integração e tratamento (Power Query).** Os dados são importados dos CSV (ou diretamente do PostgreSQL) com tipagem explícita e cultura `en-US` para decimais e datas; cria-se a coluna `data_venda` a partir de `data_hora` para ligar vendas ao calendário.

**Modelo semântico.** Esquema em estrela com fatos `item_venda`, `item_compra` e `historico_preco`, dimensões `produto`, `categoria`, `fornecedor`, `promocao`, `venda`/`forma_pagamento` e uma tabela `Calendario` (DAX) marcada como tabela de datas. Relacionamentos um-para-muitos, filtro de direção única; o relacionamento entre `Calendario` e `historico_preco` é inativo e acionado por `USERELATIONSHIP`.

**Medidas DAX.** 41 medidas (arquivo `powerbi/medidas.dax`) organizadas em vendas e resultado, meta e status, precificação, compras e fornecedores e promoções.

**Páginas.**

1. *Visão Executiva* — receita, lucro, margem × meta, gap por categoria e evolução mensal.
2. *Precificação por Produto* — preço praticado × preço sugerido, status da margem, dispersão receita × margem e reajustes por mês.
3. *Custos e Fornecedores* — evolução do custo, inflação acumulada e economia potencial por fornecedor.
4. *Promoções* — desconto concedido, margem dentro e fora de promoção e impacto por campanha.

O dashboard é salvo como `powerbi/dashboard_margem_precificacao.pbix`; o passo a passo de montagem está em `powerbi/README.md`.

# 9. Origem dos dados e tratamento

> **Atenção — seção a ser ajustada por você.** Os dados deste repositório foram **simulados** por script (`tools/gerar_dados.py`) com parâmetros plausíveis do varejo alimentar, para permitir a construção e a validação do modelo. Se você obtiver dados reais do supermercado (mesmo que apenas uma exportação do PDV ou planilhas de compras), descreva aqui a fonte, o período e o tratamento, e substitua os CSV mantendo as mesmas colunas. Se mantiver os dados simulados, deixe claro no relatório e no vídeo que são dados de demonstração e que o modelo foi desenhado para receber os dados reais da empresa.

**Dados de demonstração utilizados:** período de 01/01/2026 a 31/10/2026; 55 produtos em 8 categorias; 10 fornecedores; 1.302 notas de compra (1.785 itens); 361 registros de histórico de preço; 9 promoções (41 vínculos produto–promoção); 4.416 vendas (20.471 itens). A simulação inclui deriva inflacionária de custos, sazonalidade em hortifruti, promoções com aumento de volume e produtos de baixa margem com reajuste lento.

**Qualidade e limitações.**

- As quantidades compradas são simuladas e **não foram reconciliadas com um controle de estoque**; por isso o modelo mede margem e custo, não estoque.
- O custo usado na venda é o da última compra (custo de reposição), não o custo médio contábil.
- O modelo considera apenas margem **bruta**; despesas operacionais, impostos e perdas não foram modelados.
- Não há dados de concorrência; reajustes classificados como "alinhamento com concorrência" são apenas um motivo informado.

# 10. Resultados obtidos (dados de demonstração)

Os valores abaixo foram obtidos pelas consultas de `04_consultas_kpi.sql` (executadas em PostgreSQL) e devem ser idênticos aos exibidos no Power BI (passo de validação em `powerbi/README.md`).

| Indicador | Resultado |
|---|---|
| Nº de vendas / ticket médio | 4.416 / R$ 92,66 |
| Receita líquida | R$ 409.168,31 |
| CMV | R$ 316.198,20 |
| Lucro bruto | R$ 92.969,05 |
| **Margem bruta global** | **22,7%** |
| Desconto concedido | R$ 2.935,80 (0,7% da receita bruta) |

**Principais achados**

1. **Mercearia é o maior desvio:** margem de 12,1% contra meta de 25% (−12,9 p.p.); as demais categorias ficam de 0,8 a 3,2 p.p. abaixo da meta.
2. **Margem negativa em itens de alto giro:** Café Torrado (3 meses) e Óleo de Soja (3 meses), além de Carne Moída (1 mês), foram vendidos abaixo do custo de reposição porque o preço não acompanhou o custo.
3. **Pressão de custos:** entre janeiro e outubro o custo médio de compra subiu 31,7% no café, 19,7% no tomate, 18,3% na alface, 16,8% no óleo de soja e 16,7% no leite.
4. **Precificação:** 30 produtos estão com preço atual abaixo do preço sugerido pela meta; o maior ajuste é o do Arroz 5 kg (cerca de R$ 8,90, com margem atual negativa).
5. **Promoções corroem margem:** itens em promoção operaram com margem de 16,2% contra 23,1% fora de promoção (−6,9 p.p.); as campanhas "Feirão do Café da Manhã" (9,8%) e "Churrasco de Junho" (9,9%) tiveram as piores margens, pois incidiram sobre itens que já tinham margem baixa.
6. **Mês crítico:** junho teve a menor margem do ano (20,9%), coincidindo com duas campanhas seguidas.

# 11. Conclusão

O projeto entregou um modelo de dados normalizado nos níveis conceitual, lógico e físico, scripts SQL validados em PostgreSQL e um dashboard em Power BI que transforma dados de compras, preços e vendas em indicadores de margem e precificação. Nos dados de demonstração, a solução evidenciou onde a margem se perde — categorias abaixo da meta, preços que não acompanham o custo e promoções sobre itens de baixa margem — e quantificou o reajuste necessário por produto. Como próximos passos, recomenda-se carregar os dados reais da empresa, incluir despesas e perdas para chegar à margem líquida e automatizar a atualização diária do dashboard.

# Referências

ELMASRI, R.; NAVATHE, S. B. **Sistemas de banco de dados**. 7. ed. São Paulo: Pearson, 2018.

HEUSER, C. A. **Projeto de banco de dados**. 6. ed. Porto Alegre: Bookman, 2009.

KIMBALL, R.; ROSS, M. **The data warehouse toolkit**: the definitive guide to dimensional modeling. 3. ed. Indianapolis: Wiley, 2013.

RUSSO, M.; FERRARI, A. **The definitive guide to DAX**. 2. ed. Redmond: Microsoft Press, 2019.

THE POSTGRESQL GLOBAL DEVELOPMENT GROUP. **PostgreSQL Documentation**. Disponível em: <https://www.postgresql.org/docs/>.

MICROSOFT. **Documentação do Power BI**. Disponível em: <https://learn.microsoft.com/pt-br/power-bi/>.

NAÇÕES UNIDAS BRASIL. **Objetivos de Desenvolvimento Sustentável**. Disponível em: <https://brasil.un.org/pt-br/sdgs>.
