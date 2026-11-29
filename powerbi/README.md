# Power BI — Dashboard de Margem de Lucro e Precificação

> O arquivo **`.pbix`** é gerado pelo Power BI Desktop (formato binário proprietário), por isso ele **não vem pronto neste repositório**.
> Esta pasta contém tudo o que é necessário para montá-lo em cerca de **1h30**, e depois você salva como
> `powerbi/dashboard_margem_precificacao.pbix` e o envia ao GitHub.

| Arquivo | Para que serve |
|---|---|
| `consultas_power_query.m` | Importa os 10 CSV com os tipos corretos (parâmetro `CaminhoDados`) |
| `medidas.dax` | Tabela `Calendario` + todas as medidas (KPIs) prontas para colar |
| `tema_margem_precificacao.json` | Tema de cores (Exibição > Temas > Procurar temas) |

## Passo 1 — Importar os dados

1. Abra o **Power BI Desktop** (versão gratuita; precisa de Windows).
2. **Página Inicial > Transformar dados** (abre o Power Query).
3. **Gerenciar parâmetros > Novo parâmetro**: nome `CaminhoDados`, tipo **Texto**, valor = pasta dos CSV terminada em `\`, por exemplo `C:\projeto\database\data\`.
4. Crie as consultas de `consultas_power_query.m`, **na ordem**: `fnCsv` primeiro e depois as 10 tabelas (Nova fonte > Consulta em branco > Editor avançado > colar o bloco > renomear a consulta).
5. **Fechar e aplicar.**

*Alternativa:* se você instalou o PostgreSQL e executou os scripts da pasta `database/`, use **Obter dados > Banco de dados PostgreSQL** e selecione as tabelas do esquema `supermercado`.

> Dados reais do supermercado? Basta exportar as mesmas colunas (veja o dicionário de dados no relatório técnico) e substituir os CSV. O dashboard continua funcionando.

## Passo 2 — Modelo (visão Modelo)

Todos os relacionamentos são **um-para-muitos**, filtro em **direção única** (da dimensão para o fato):

| De (lado 1) | Para (lado N) | Ativo |
|---|---|---|
| `categoria[id_categoria]` | `produto[id_categoria]` | Sim |
| `produto[id_produto]` | `item_venda[id_produto]` | Sim |
| `produto[id_produto]` | `item_compra[id_produto]` | Sim |
| `produto[id_produto]` | `historico_preco[id_produto]` | Sim |
| `venda[id_venda]` | `item_venda[id_venda]` | Sim |
| `forma_pagamento[id_forma_pagamento]` | `venda[id_forma_pagamento]` | Sim |
| `promocao[id_promocao]` | `item_venda[id_promocao]` | Sim |
| `fornecedor[id_fornecedor]` | `compra[id_fornecedor]` | Sim |
| `compra[id_compra]` | `item_compra[id_compra]` | Sim |
| `Calendario[Date]` | `venda[data_venda]` | Sim |
| `Calendario[Date]` | `compra[data_compra]` | Sim |
| `Calendario[Date]` | `historico_preco[data_inicio]` | **Não** (inativo, usado por `USERELATIONSHIP`) |

O Power BI costuma detectar vários automaticamente; confira todos. A tabela `promocao_produto` (ponte) é opcional e **não** precisa ser importada.

## Passo 3 — Calendário e medidas

1. **Modelagem > Nova tabela**: cole o bloco `Calendario` de `medidas.dax`.
2. Selecione a tabela > **Marcar como tabela de datas** (coluna `Date`).
3. Classifique `Mes` por `MesNum` e `DiaSemana` por `DiaSemanaNum` (Ferramentas de coluna > Classificar por coluna).
4. **Nova medida** para cada bloco do arquivo (dica: crie uma tabela vazia `_Medidas` para guardá-las).
5. Ajuste os formatos: moeda (R$) nas medidas de valor, `0,0%` nas de margem, `0,0` nas de p.p.

## Passo 4 — Validação (faça antes de montar os gráficos)

Crie 6 cartões sem filtros. Os valores devem ser **idênticos** aos do SQL (`04_consultas_kpi.sql`) para os dados simulados fornecidos:

| Medida | Valor esperado |
|---|---|
| Nº de Vendas | 4.416 |
| Receita Líquida | R$ 409.168,31 |
| CMV | R$ 316.198,20 |
| Lucro Bruto | R$ 92.969,05 |
| Margem Bruta % | 22,7% |
| Ticket Médio | R$ 92,66 |

Se divergir, quase sempre é (a) relacionamento faltando/invertido ou (b) CSV lido com cultura errada (decimal virando milhar). Reveja o `"en-US"` no `fnCsv`.

## Passo 5 — Páginas do relatório

Aplique o tema `tema_margem_precificacao.json`. Use segmentações de dados (slicers) de **Mês** (`Calendario[AnoMes]`) e **Categoria** nas páginas 1 e 2.

### Página 1 — Visão Executiva
- **Cartões:** Receita Líquida · Lucro Bruto · Margem Bruta % · Meta de Margem % · Gap vs Meta (p.p.) · Desconto Concedido
- **Linhas:** eixo `Calendario[AnoMes]`; valores `Margem Bruta %` e `Meta de Margem %`
- **Barras agrupadas:** eixo `categoria[nome]`; valores `Margem Bruta %` e `Meta de Margem %`
- **Colunas:** `Lucro Bruto` por mês

### Página 2 — Precificação por Produto
- **Cartões:** Produtos Abaixo da Meta · Produtos com Margem Negativa · % Produtos Abaixo da Meta
- **Tabela:** `produto[nome]`, `categoria[nome]`, Preço Médio Praticado, Custo Médio de Reposição, Margem Bruta %, Meta de Margem %, **Status da Margem** (cor da fonte pela medida `Cor do Status`), Preço Sugerido pela Meta, Ajuste de Preço Necessário — ordenada por ajuste (decrescente)
- **Dispersão:** X = Receita Líquida, Y = Margem Bruta %, detalhes = `produto[nome]`, tamanho = Lucro Bruto
- **Colunas:** `Reajustes de Preço` por `Calendario[AnoMes]`

### Página 3 — Custos e Fornecedores
- **Linhas:** `Custo Médio de Compra` por mês com segmentação de `produto[nome]`
- **Linhas:** `Variação de Custo vs Jan/26 %` por mês, legenda `categoria[nome]`
- **Barras:** `Custo Médio de Compra` por `fornecedor[razao_social]` (use a segmentação de produto)
- **Tabela:** fornecedor, Valor Comprado, Qtd Comprada, Custo Médio de Compra, Economia Potencial
- **Cartão:** Economia Potencial (fornecedor mais barato)

> Atenção: a segmentação por fornecedor afeta apenas as compras (fornecedor não se liga às vendas).

### Página 4 — Promoções
- **Cartões:** % da Receita em Promoção · Impacto da Promoção na Margem (p.p.)
- **Tabela:** `promocao[nome]`, `promocao[percentual_desconto]`, Desconto Concedido, Receita Líquida, Lucro Bruto, Margem Bruta %
- **Colunas agrupadas:** Margem em Promoção % × Margem sem Promoção %
- **Barras:** Desconto Concedido por promoção

### Página 5 (opcional) — Alertas
- **Matriz:** linhas `produto[nome]`, colunas `Calendario[Mes]`, valores `Margem Bruta %` com formatação condicional pela `Cor do Status`
- Filtro de nível visual: `Status da Margem` diferente de "Na meta"

## Passo 6 — Salvar e entregar

1. **Arquivo > Salvar como** `dashboard_margem_precificacao.pbix` dentro de `powerbi/`.
2. Mantenha o parâmetro `CaminhoDados` apontando para a pasta de dados (os dados já ficam embutidos no `.pbix`).
3. Confira o tamanho do arquivo (deve ficar abaixo de 25 MB; o limite do GitHub pelo navegador é 25 MB).
4. Faça o commit/push.
