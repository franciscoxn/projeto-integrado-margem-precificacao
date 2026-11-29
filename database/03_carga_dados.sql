-- =====================================================================
-- Carga dos dados (CSV em database/data/) - executar com psql, a partir
-- da RAIZ do repositorio:
--   psql -U <usuario> -d <banco> -f database/03_carga_dados.sql
-- (\copy e um comando do psql: le o arquivo no computador do cliente)
-- Ordem respeita as chaves estrangeiras.
-- =====================================================================
SET search_path TO supermercado;

\copy categoria        (id_categoria, nome, margem_meta_pct) FROM 'database/data/categoria.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy fornecedor       (id_fornecedor, razao_social, cnpj, cidade, uf, ativo) FROM 'database/data/fornecedor.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy produto          (id_produto, id_categoria, sku, nome, unidade_medida, ativo, data_cadastro) FROM 'database/data/produto.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy forma_pagamento  (id_forma_pagamento, descricao) FROM 'database/data/forma_pagamento.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy compra           (id_compra, id_fornecedor, numero_nota, data_compra) FROM 'database/data/compra.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy item_compra      (id_item_compra, id_compra, id_produto, quantidade, custo_unitario) FROM 'database/data/item_compra.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy historico_preco  (id_historico_preco, id_produto, preco_venda, data_inicio, data_fim, motivo) FROM 'database/data/historico_preco.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy promocao         (id_promocao, nome, percentual_desconto, data_inicio, data_fim) FROM 'database/data/promocao.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy promocao_produto (id_promocao, id_produto) FROM 'database/data/promocao_produto.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy venda            (id_venda, id_forma_pagamento, data_hora) FROM 'database/data/venda.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy item_venda       (id_item_venda, id_venda, id_produto, id_promocao, quantidade, preco_unitario_tabela, desconto_unitario, custo_unitario) FROM 'database/data/item_venda.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')

-- Como os IDs foram informados explicitamente, ajusta as sequencias
-- para que novos INSERTs continuem a partir do maior ID existente.
SELECT setval(pg_get_serial_sequence('supermercado.categoria','id_categoria'),               (SELECT MAX(id_categoria) FROM categoria));
SELECT setval(pg_get_serial_sequence('supermercado.fornecedor','id_fornecedor'),             (SELECT MAX(id_fornecedor) FROM fornecedor));
SELECT setval(pg_get_serial_sequence('supermercado.produto','id_produto'),                   (SELECT MAX(id_produto) FROM produto));
SELECT setval(pg_get_serial_sequence('supermercado.forma_pagamento','id_forma_pagamento'),   (SELECT MAX(id_forma_pagamento) FROM forma_pagamento));
SELECT setval(pg_get_serial_sequence('supermercado.compra','id_compra'),                     (SELECT MAX(id_compra) FROM compra));
SELECT setval(pg_get_serial_sequence('supermercado.item_compra','id_item_compra'),           (SELECT MAX(id_item_compra) FROM item_compra));
SELECT setval(pg_get_serial_sequence('supermercado.historico_preco','id_historico_preco'),   (SELECT MAX(id_historico_preco) FROM historico_preco));
SELECT setval(pg_get_serial_sequence('supermercado.promocao','id_promocao'),                 (SELECT MAX(id_promocao) FROM promocao));
SELECT setval(pg_get_serial_sequence('supermercado.venda','id_venda'),                       (SELECT MAX(id_venda) FROM venda));
SELECT setval(pg_get_serial_sequence('supermercado.item_venda','id_item_venda'),             (SELECT MAX(id_item_venda) FROM item_venda));

-- Conferencia rapida
SELECT 'categoria' AS tabela, COUNT(*) AS linhas FROM categoria
UNION ALL SELECT 'fornecedor', COUNT(*) FROM fornecedor
UNION ALL SELECT 'produto', COUNT(*) FROM produto
UNION ALL SELECT 'compra', COUNT(*) FROM compra
UNION ALL SELECT 'item_compra', COUNT(*) FROM item_compra
UNION ALL SELECT 'historico_preco', COUNT(*) FROM historico_preco
UNION ALL SELECT 'promocao', COUNT(*) FROM promocao
UNION ALL SELECT 'promocao_produto', COUNT(*) FROM promocao_produto
UNION ALL SELECT 'forma_pagamento', COUNT(*) FROM forma_pagamento
UNION ALL SELECT 'venda', COUNT(*) FROM venda
UNION ALL SELECT 'item_venda', COUNT(*) FROM item_venda;
