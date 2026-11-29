-- =====================================================================
-- Consultas de validacao dos KPIs (mesma logica das medidas DAX)
-- =====================================================================
SET search_path TO supermercado;

-- KPI 1: Margem bruta global e por mes --------------------------------
SELECT date_trunc('month', data_venda)::date AS mes,
       ROUND(SUM(receita_liquida), 2) AS receita_liquida,
       ROUND(SUM(lucro_bruto), 2)     AS lucro_bruto,
       ROUND(100 * SUM(lucro_bruto) / SUM(receita_liquida), 2) AS margem_pct
FROM vw_item_venda_margem
GROUP BY 1 ORDER BY 1;

-- KPI 2: Margem por categoria x meta ------------------------------------
SELECT m.categoria, c.margem_meta_pct,
       ROUND(100 * SUM(m.lucro_bruto) / SUM(m.receita_liquida), 2) AS margem_real_pct,
       ROUND(100 * SUM(m.lucro_bruto) / SUM(m.receita_liquida) - c.margem_meta_pct, 2) AS gap_pp
FROM vw_item_venda_margem m
JOIN categoria c ON c.id_categoria = m.id_categoria
GROUP BY m.categoria, c.margem_meta_pct
ORDER BY gap_pp;

-- KPI 3: Produtos com margem negativa (mes a mes) -------------------------
SELECT mes, produto, margem_pct, receita_liquida, lucro_bruto
FROM vw_margem_produto_mes
WHERE situacao = 'Negativa'
ORDER BY lucro_bruto;

-- KPI 4: Quantidade de produtos abaixo da meta por mes ----------------------
SELECT mes,
       COUNT(*) FILTER (WHERE situacao = 'Abaixo da meta') AS abaixo_da_meta,
       COUNT(*) FILTER (WHERE situacao = 'Negativa')       AS margem_negativa,
       COUNT(*)                                            AS produtos_vendidos
FROM vw_margem_produto_mes
GROUP BY mes ORDER BY mes;

-- KPI 5: Variacao do custo de reposicao (primeiro x ultimo mes) -----------
WITH mensal AS (
    SELECT produto, mes,
           SUM(valor_comprado) / SUM(qtd_comprada) AS custo_medio
    FROM vw_custo_fornecedor_mes
    GROUP BY produto, mes
)
SELECT a.produto,
       ROUND(a.custo_medio, 2) AS custo_jan,
       ROUND(b.custo_medio, 2) AS custo_out,
       ROUND(100 * (b.custo_medio / a.custo_medio - 1), 1) AS variacao_pct
FROM mensal a
JOIN mensal b ON b.produto = a.produto AND b.mes = DATE '2026-10-01'
WHERE a.mes = DATE '2026-01-01'
ORDER BY variacao_pct DESC
LIMIT 10;

-- KPI 6: Comparativo de custo entre fornecedores (mesmo produto) -----------
SELECT produto, fornecedor,
       ROUND(SUM(valor_comprado) / SUM(qtd_comprada), 2) AS custo_medio_periodo
FROM vw_custo_fornecedor_mes
GROUP BY produto, fornecedor
ORDER BY produto, custo_medio_periodo;

-- KPI 7: Impacto das promocoes na margem ------------------------------------
SELECT promocao, percentual_desconto, desconto_concedido, receita_liquida, lucro_bruto, margem_pct
FROM vw_impacto_promocao ORDER BY data_inicio;

-- KPI 8: Margem dentro x fora de promocao -------------------------------------
SELECT CASE WHEN id_promocao IS NULL THEN 'Sem promocao' ELSE 'Em promocao' END AS grupo,
       ROUND(SUM(receita_liquida), 2) AS receita_liquida,
       ROUND(100 * SUM(lucro_bruto) / SUM(receita_liquida), 2) AS margem_pct
FROM vw_item_venda_margem
GROUP BY 1;

-- KPI 9: Reajustes de preco por mes ------------------------------------------------
SELECT date_trunc('month', data_inicio)::date AS mes, COUNT(*) AS reajustes
FROM historico_preco
WHERE motivo <> 'Preço inicial'
GROUP BY 1 ORDER BY 1;

-- KPI 10: Preco atual x preco sugerido (produtos que exigem ajuste) ------------------
SELECT produto, categoria, custo_reposicao, preco_atual, margem_atual_pct,
       margem_meta_pct, preco_sugerido, ajuste_necessario
FROM vw_preco_sugerido
WHERE ajuste_necessario > 0
ORDER BY ajuste_necessario DESC;
