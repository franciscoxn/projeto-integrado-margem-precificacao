// =====================================================================
// POWER QUERY (linguagem M) - importacao dos CSV de database/data/
// Como usar: Power BI Desktop > Transformar dados > Nova Fonte > Consulta
// em branco > Editor Avancado. Crie, NESTA ORDEM, os itens abaixo, colando
// cada bloco como uma consulta separada (o nome da consulta e o titulo).
// Culture "en-US" evita erro de decimal/data em Windows configurado em pt-BR.
// =====================================================================

// ---- Parametro: CaminhoDados (Gerenciar Parametros > Novo, tipo Texto) ----
// Valor atual de exemplo (termine com a barra invertida):
//   "C:\projeto-integrado-margem-precificacao\database\data\"

// ---- Consulta: fnCsv (funcao auxiliar) --------------------------------
(arquivo as text, tipos as list) as table =>
let
    Fonte   = Csv.Document(File.Contents(CaminhoDados & arquivo),
                [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabeca  = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipado  = Table.TransformColumnTypes(Cabeca, tipos, "en-US")
in
    Tipado

// ---- Consulta: categoria ----------------------------------------------
let
    Fonte = fnCsv("categoria.csv", {{"id_categoria", Int64.Type}, {"nome", type text}, {"margem_meta_pct", type number}})
in
    Fonte

// ---- Consulta: fornecedor ---------------------------------------------
let
    Fonte = fnCsv("fornecedor.csv", {{"id_fornecedor", Int64.Type}, {"razao_social", type text}, {"cnpj", type text},
                                     {"cidade", type text}, {"uf", type text}, {"ativo", type logical}})
in
    Fonte

// ---- Consulta: produto ------------------------------------------------
let
    Fonte = fnCsv("produto.csv", {{"id_produto", Int64.Type}, {"id_categoria", Int64.Type}, {"sku", type text},
                                  {"nome", type text}, {"unidade_medida", type text}, {"ativo", type logical},
                                  {"data_cadastro", type date}})
in
    Fonte

// ---- Consulta: forma_pagamento ----------------------------------------
let
    Fonte = fnCsv("forma_pagamento.csv", {{"id_forma_pagamento", Int64.Type}, {"descricao", type text}})
in
    Fonte

// ---- Consulta: compra -------------------------------------------------
let
    Fonte = fnCsv("compra.csv", {{"id_compra", Int64.Type}, {"id_fornecedor", Int64.Type}, {"numero_nota", type text},
                                 {"data_compra", type date}})
in
    Fonte

// ---- Consulta: item_compra --------------------------------------------
let
    Fonte = fnCsv("item_compra.csv", {{"id_item_compra", Int64.Type}, {"id_compra", Int64.Type}, {"id_produto", Int64.Type},
                                      {"quantidade", type number}, {"custo_unitario", type number}})
in
    Fonte

// ---- Consulta: historico_preco ----------------------------------------
let
    Fonte = fnCsv("historico_preco.csv", {{"id_historico_preco", Int64.Type}, {"id_produto", Int64.Type},
                                          {"preco_venda", type number}, {"data_inicio", type date},
                                          {"data_fim", type date}, {"motivo", type text}})
in
    Fonte

// ---- Consulta: promocao -----------------------------------------------
let
    Fonte = fnCsv("promocao.csv", {{"id_promocao", Int64.Type}, {"nome", type text}, {"percentual_desconto", type number},
                                   {"data_inicio", type date}, {"data_fim", type date}})
in
    Fonte

// ---- Consulta: venda (cria a coluna data_venda para ligar ao calendario) ----
let
    Fonte = fnCsv("venda.csv", {{"id_venda", Int64.Type}, {"id_forma_pagamento", Int64.Type}, {"data_hora", type datetime}}),
    DataVenda = Table.AddColumn(Fonte, "data_venda", each DateTime.Date([data_hora]), type date)
in
    DataVenda

// ---- Consulta: item_venda ---------------------------------------------
let
    Fonte = fnCsv("item_venda.csv", {{"id_item_venda", Int64.Type}, {"id_venda", Int64.Type}, {"id_produto", Int64.Type},
                                     {"id_promocao", Int64.Type}, {"quantidade", type number},
                                     {"preco_unitario_tabela", type number}, {"desconto_unitario", type number},
                                     {"custo_unitario", type number}})
in
    Fonte

// ---------------------------------------------------------------------
// ALTERNATIVA: ler direto do PostgreSQL (se o banco estiver instalado)
//   Obter dados > Banco de dados PostgreSQL > servidor/banco > esquema
//   "supermercado" > marcar as 10 tabelas (nao e preciso importar as views).
//   (O conector exige o driver Npgsql, instalado junto com o Power BI
//   em versoes recentes; se pedir, baixe em npgsql.org.)
// ---------------------------------------------------------------------
