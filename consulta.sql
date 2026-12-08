-- conhecendo a base de dados
select * from CO.STORES
select count(*) from CO.STORES

-- Quantos pedidos há em cada status?
SELECT order_status, COUNT(*) AS qtd_pedidos
FROM co.orders
GROUP BY order_status;

-- Com INNER JOIN, quantos produtos diferentes aparecem nos itens vendidos?
SELECT COUNT(DISTINCT p.product_id) AS produtos
FROM co.products p
INNER JOIN co.order_items oi ON oi.product_id = p.product_id;

-- Troque para LEFT JOIN e filtre quem NÃO tem item de pedido.
SELECT p.product_id, p.product_name
FROM co.products p
LEFT JOIN co.order_items oi ON oi.product_id = p.product_id
WHERE oi.order_id IS NULL;

-- QUERY 1 - Vendas por produto e loja

SELECT
    order_id,
    data_pedido,
    status,
    loja,
    produto,
    preco_unitario,
    quantidade,
    valor_item,
    total_linhas
FROM (
    SELECT
        oi.order_id,
        oi.line_item_id,
        TO_CHAR(o.order_tms, 'YYYY-MM-DD')  AS data_pedido,
        o.order_status                      AS status,
        s.store_name                        AS loja,
        p.product_name                      AS produto,
        oi.unit_price                       AS preco_unitario,
        oi.quantity                         AS quantidade,
        oi.unit_price * oi.quantity         AS valor_item,
        COUNT(*) OVER ()                    AS total_linhas
    FROM co.order_items oi
    LEFT JOIN co.orders   o ON o.order_id = oi.order_id
    LEFT JOIN co.products p ON p.product_id = oi.product_id
    LEFT JOIN co.stores   s ON s.store_id = o.store_id
    WHERE o.order_status = 'COMPLETE'
)
ORDER BY order_id, line_item_id;

-- QUERY 2 — Estoque por loja física (com localização)
-- Objetivo: analisar o estoque e a distribuição geográfica das lojas.
-- Relacionamento: INVENTORY com LEFT JOIN em STORES e PRODUCTS
--                 (2 LEFT JOIN).
-- Filtro: só lojas físicas (a loja Online não tem endereço físico).
-- 1 linha = 1 produto em 1 loja.

SELECT
    s.store_name        AS loja,
    s.latitude,
    s.longitude,
    p.product_name      AS produto,
    p.unit_price        AS preco_tabela,
    i.product_inventory AS estoque
FROM co.inventory i
LEFT JOIN co.stores   s ON s.store_id   = i.store_id
LEFT JOIN co.products p ON p.product_id = i.product_id
WHERE s.physical_address IS NOT NULL
ORDER BY s.store_name, p.product_name;
