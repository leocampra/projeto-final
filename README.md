**Aluno:** Leonardo Prado **Turma:** Visualização de Dados e Business Intelligence T4

## Objetivo

Analisar as vendas e o estoque de uma loja de roupas com uma loja Online e 22 lojas físicas, para responder:

1. Quanto vale uma venda típica, e quais produtos e lojas mais faturam?
2. Como o estoque está distribuído pelas lojas e pelos continentes?
3. O estoque de cada loja combina com o quanto ela vende?

## Base de dados

| Tabela | O que guarda | Fato ou Dimensão? |
| -- | -- | -- |
| CO.CUSTOMERS | Informações cadastrais de clientes | DIMENSÃO |
| CO.INVENTORY | Estoque de cada produto em cada loja | FATO |
| CO.ORDERS | Pedidos: data, cliente, loja e status (COMPLETE, CANCELLED, REFUNDED) | FATO |
| CO.ORDER_ITEMS | Itens de cada pedido: produto, preço cobrado e quantidade | FATO |
| CO.PRODUCTS | Produtos e preço de tabela | DIMENSÃO |
| CO.SHIPMENTS | Lógistica | FATO |
| CO.STORES | Lojas: nome (cidade), endereço, latitude e longitude. A loja Online não tem endereço | DIMENSÃO |

## Problemas a ser resolvido

Uma rede de lojas de roupas vende pela internet (loja Online) e em 22 lojas físicas espalhadas pelo mundo. A diretoria quer entender quanto vende, o que vende, onde vende e se o estoque de cada loja combina com as vendas.

## DESAFIO

A diretoria precisa de duas informações:

**Query 1 — Vendas por produto e loja**
- Objetivo: analisar o valor vendido por produto, por loja e ao longo do tempo.
- Relacionamento sugerido: ORDER_ITEMS com LEFT JOIN em ORDERS, PRODUCTS e STORES.

**Query 2 — Estoque por loja física (com localização)**
- Objetivo: analisar o estoque e a distribuição geográfica das lojas.
- Relacionamento sugerido: INVENTORY com LEFT JOIN em STORES e PRODUCTS.

## Principais resultados

### Vendas (Query 1)

| Medida | Valor do item |
|---|---|
| Média | 78,79 |
| Mediana | 65,45 |
| Mínimo | 5,65 |
| Máximo | 245,60 |
| Desvio padrão | 52,84 |

![Histograma do valor do item](graficos/q1_histograma_valor_item.png)

- A média é maior que a mediana: poucos itens caros puxam a média para cima (assimetria à direita). Para descrever o item típico, a mediana é melhor.
- **1 outliers** acima de 230,67. São produtos caros comprados em 5 unidades: vendas legítimas, não erros.
Fazendo analise dos dados levantei a seguinte pergunta. Olhando as colunas preco_unitario e quantidade dos outliers. Eles são erro ou venda legítima? Devem ser apagados?
A conclusão é que não deve ser apagada sem antes validar se de fato não existem 5 vendas para o item apontado pelo outliers uma vez que existem vendas de 1 a 4 do mesmo item, no outilers apresentou 5 vendas do item.
- A **loja Online fatura 70,4 %** do total (211.107,78 de 299.889,62). O valor típico de um item, porém, é quase igual nos dois tipos de loja (mediana 66,56 × 63,36). A diferença está no volume, não no tamanho da venda.
- O faturamento mensal cresce até **janeiro de 2022** (32.845,05). As quedas em fevereiro de 2021 e abril de 2022 vêm de **meses incompletos** (os dados começam em 08/02/2021 e terminam em 12/04/2022), não de queda real.
![Faturamento mensal](graficos/q1_faturamento_mensal.png)

### Estoque (Query 2)

| Medida | Unidades por produto e loja |
|---|---|
| Média | 6,08 |
| Mediana | 5 |
| Mínimo | 0 |
| Máximo | 25 |

![Boxplot do estoque por continente](graficos/q2_boxplot_continente.png)

- **30 produtos estão zerados** (ruptura). Madrid e Mumbai têm 4 cada.
- **6 outliers** acima de 18 unidades. O maior é Girl's Hoodie (White) em Sydney, com 25. São candidatos a transferência entre lojas ou promoção.
- Os continentes têm estoques parecidos por produto. A Oceania tem a maior média (7,26) e a Europa, a menor (5,35).
- **London tem só 1 produto no estoque**, mas fez 27 pedidos. Vale confirmar se o cadastro de estoque dessa loja está completo.

![Estoque x faturamento](graficos/desafio_estoque_x_faturamento.png)

Buenos Aires tem o maior estoque (299 unidades) e está entre as 3 lojas físicas que menos faturam. A correlação entre unidades em estoque e faturamento é fraca e negativa (−0,2). **O estoque não está distribuído de acordo com a demanda.**

## Como executar

Pré-requisitos: Python 3.10 ou mais recente.

```bash
git clone <link-do-repositorio>
cd <pasta-do-repositorio>
pip install pandas matplotlib seaborn
python analise.py
```

Os gráficos são salvos na pasta `graficos/`. Para refazer os CSVs, rode as consultas de `consultas.sql` no FreeSQL e baixe o resultado com os nomes `query_01.csv` e `query_02.csv`.

## Estrutura do repositório

```
├── README.md
├── consulta.sql      
├── query_01.csv       
├── query_02.csv       
├── analise.py         
└── graficos/         
```


