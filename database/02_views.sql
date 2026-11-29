-- =====================================================================
-- Views analiticas (camada de consumo do Power BI e dos KPIs)
-- Execucao: psql -U <usuario> -d <banco> -f database/02_views.sql
-- =====================================================================
SET search_path TO supermercado;

-- 1) Item de venda enriquecido com receita, custo e lucro --------------
CREATE OR REPLACE VIEW vw_item_venda_margem AS
SELECT
    iv.id_item_venda,
    v.id_venda,
    v.data_hora,
    v.data_hora::date                                   AS data_venda,
    p.id_produto,
    p.nome                                              AS produto,
    c.id_categoria,
    c.nome                                              AS categoria,
    iv.id_promocao,
    iv.quantidade,
    ROUND(iv.quantidade * iv.preco_unitario_tabela, 2)  AS receita_bruta,
    ROUND(iv.quantidade * iv.desconto_unitario, 2)      AS desconto_total,
    ROUND(iv.quantidade * (iv.preco_unitario_tabela - iv.desconto_unitario), 2) AS receita_liquida,
    ROUND(iv.quantidade * iv.custo_unitario, 2)         AS custo_total,
    ROUND(iv.quantidade * (iv.preco_unitario_tabela - iv.desconto_unitario - iv.custo_unitario), 2) AS lucro_bruto
FROM item_venda iv
JOIN venda     v ON v.id_venda     = iv.id_venda
JOIN produto   p ON p.id_produto   = iv.id_produto
JOIN categoria c ON c.id_categoria = p.id_categoria;

-- 2) Margem por produto e mes, comparada com a meta da categoria -------
CREATE OR REPLACE VIEW vw_margem_produto_mes AS
SELECT
    date_trunc('month', m.data_venda)::date             AS mes,
    m.id_produto,
    m.produto,
    m.categoria,
    SUM(m.quantidade)                                   AS qtd_vendida,
    SUM(m.receita_liquida)                              AS receita_liquida,
    SUM(m.custo_total)                                  AS custo_total,
    SUM(m.lucro_bruto)                                  AS lucro_bruto,
    ROUND(100 * SUM(m.lucro_bruto) / NULLIF(SUM(m.receita_liquida), 0), 2) AS margem_pct,
    c.margem_meta_pct,
    ROUND(100 * SUM(m.lucro_bruto) / NULLIF(SUM(m.receita_liquida), 0) - c.margem_meta_pct, 2) AS gap_meta_pp,
    CASE
        WHEN SUM(m.lucro_bruto) < 0 THEN 'Negativa'
        WHEN 100 * SUM(m.lucro_bruto) / NULLIF(SUM(m.receita_liquida), 0) < c.margem_meta_pct THEN 'Abaixo da meta'
        ELSE 'Na meta'
    END                                                 AS situacao
FROM vw_item_venda_margem m
JOIN categoria c ON c.id_categoria = m.id_categoria
GROUP BY date_trunc('month', m.data_venda), m.id_produto, m.produto, m.categoria, c.margem_meta_pct;

-- 3) Custo medio ponderado por fornecedor, produto e mes ---------------
CREATE OR REPLACE VIEW vw_custo_fornecedor_mes AS
SELECT
    date_trunc('month', cp.data_compra)::date           AS mes,
    f.id_fornecedor,
    f.razao_social                                      AS fornecedor,
    p.id_produto,
    p.nome                                              AS produto,
    SUM(ic.quantidade)                                  AS qtd_comprada,
    ROUND(SUM(ic.quantidade * ic.custo_unitario), 2)    AS valor_comprado,
    ROUND(SUM(ic.quantidade * ic.custo_unitario) / SUM(ic.quantidade), 2) AS custo_medio
FROM item_compra ic
JOIN compra     cp ON cp.id_compra     = ic.id_compra
JOIN fornecedor f  ON f.id_fornecedor  = cp.id_fornecedor
JOIN produto    p  ON p.id_produto     = ic.id_produto
GROUP BY date_trunc('month', cp.data_compra), f.id_fornecedor, f.razao_social, p.id_produto, p.nome;

-- 4) Impacto das promocoes ---------------------------------------------
CREATE OR REPLACE VIEW vw_impacto_promocao AS
SELECT
    pr.id_promocao,
    pr.nome                                             AS promocao,
    pr.percentual_desconto,
    pr.data_inicio,
    pr.data_fim,
    SUM(m.quantidade)                                   AS qtd_vendida,
    SUM(m.receita_bruta)                                AS receita_bruta,
    SUM(m.desconto_total)                               AS desconto_concedido,
    SUM(m.receita_liquida)                              AS receita_liquida,
    SUM(m.lucro_bruto)                                  AS lucro_bruto,
    ROUND(100 * SUM(m.lucro_bruto) / NULLIF(SUM(m.receita_liquida), 0), 2) AS margem_pct
FROM vw_item_venda_margem m
JOIN promocao pr ON pr.id_promocao = m.id_promocao
GROUP BY pr.id_promocao, pr.nome, pr.percentual_desconto, pr.data_inicio, pr.data_fim;

-- 5) Preco praticado x preco sugerido pela meta de margem ---------------
--    preco_sugerido = custo de reposicao / (1 - meta)
CREATE OR REPLACE VIEW vw_preco_sugerido AS
WITH ultimo_custo AS (
    SELECT DISTINCT ON (ic.id_produto)
           ic.id_produto, ic.custo_unitario AS custo_reposicao, cp.data_compra AS data_ultimo_custo
    FROM item_compra ic
    JOIN compra cp ON cp.id_compra = ic.id_compra
    ORDER BY ic.id_produto, cp.data_compra DESC, ic.id_item_compra DESC
)
SELECT
    p.id_produto,
    p.nome                                              AS produto,
    c.nome                                              AS categoria,
    c.margem_meta_pct,
    uc.custo_reposicao,
    uc.data_ultimo_custo,
    hp.preco_venda                                      AS preco_atual,
    ROUND(100 * (hp.preco_venda - uc.custo_reposicao) / hp.preco_venda, 2) AS margem_atual_pct,
    ROUND(uc.custo_reposicao / (1 - c.margem_meta_pct / 100), 2)           AS preco_sugerido,
    ROUND(uc.custo_reposicao / (1 - c.margem_meta_pct / 100) - hp.preco_venda, 2) AS ajuste_necessario
FROM produto p
JOIN categoria c        ON c.id_categoria = p.id_categoria
JOIN ultimo_custo uc    ON uc.id_produto  = p.id_produto
JOIN historico_preco hp ON hp.id_produto  = p.id_produto AND hp.data_fim IS NULL;
