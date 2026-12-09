'''
pip install pandas matplotlib seaborn
'''
from pathlib import Path
import pandas as pd 
import seaborn as sns
import matplotlib.pyplot as plt

pasta = Path(__file__).parent

for arquivo in ["query_01.csv", "query_02.csv"]:
    if not (pasta / arquivo).exists():
        raise FileNotFoundError(f"Salve {arquivo} na pasta {pasta}")

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
pd.set_option("display.float_format", "{:,.2f}".format)
sns.set_theme(style="whitegrid")

pasta_graficos = pasta / "graficos"
pasta_graficos.mkdir(exist_ok=True)

def mostrar_grafico(nome_arquivo):
    """Salva o gráfico atual em graficos e exibe na tela."""
    plt.tight_layout()
    plt.savefig(pasta_graficos / nome_arquivo, dpi=110)
    plt.show()
    plt.close()

def outliers_iqr(serie):
    """Devolve os limites pela regra do IQR (1,5 x IQR) e a máscara dos outliers."""
    q1, q3 = serie.quantile([0.25, 0.75])
    iqr = q3 - q1
    limite_inferior = q1 - 1.5 * iqr
    limite_superior = q3 + 1.5 * iqr
    mascara = (serie < limite_inferior) | (serie > limite_superior)
    return limite_inferior, limite_superior, mascara

# =====================================================================
# EXERCÍCIO 1 — Carregar e conhecer a base de vendas
# Pergunta: o que tem neste arquivo?
# =====================================================================

# a) Leitura (exemplo resolvido). O Oracle exporta os nomes das colunas em
#    MAIÚSCULAS; a segunda linha passa tudo para minúsculas.

vendas = pd.read_csv(pasta / "query_01.csv")
vendas.columns = vendas.columns.str.lower()
print(vendas.columns.tolist())

# b) Mostre o formato, as 5 primeiras linhas e os tipos das colunas.
#    Dica: .shape, .head() e .info()
print(vendas.head())
print(vendas.shape)
vendas.info()

# c) A coluna data_pedido veio como texto (object). Converta para data.
#    Dica: pd.to_datetime(...)
vendas["data_pedido"] = pd.to_datetime(vendas["data_pedido"])

# d) Quantos pedidos, lojas e produtos diferentes existem?
#    Dica: .nunique() nas colunas order_id, loja e produto
print("Pedidos:", vendas["order_id"].nunique())                 
print("Lojas:", vendas["loja"].nunique())                       
print("Produtos:", vendas["produto"].nunique())                 

# =====================================================================
# EXERCÍCIO 2 — Qualidade dos dados
# Pergunta: posso confiar neste arquivo para calcular médias e totais?
# =====================================================================

# a) Conte os nulos de cada coluna e as linhas duplicadas.
#    Confira: 0 nulos e 0 duplicadas.
print("Linhas duplicadas:", vendas.duplicated().sum())
print("Total de nulos:", vendas.isnull().sum())

# b) O WHERE da Query 1 funcionou? Conte os valores da coluna status.
#    Confira: só COMPLETE, 3806.
print(vendas["status"].value_counts()) 

# c) Qual a data do primeiro e do último pedido? Dica: .min() e .max()
print("Primeiro pedido:", vendas["data_pedido"].min().date())
print("Último pedido:  ", vendas["data_pedido"].max().date())

# =====================================================================
# EXERCÍCIO 3 — Estatística descritiva do valor do item
# =====================================================================

valor = vendas["valor_item"]

# a) Média, mediana, mínimo, máximo e desvio padrão
print(f"Média: {valor.mean():,.2f}") 
print(f"Mediana: {valor.median():,.2f}") 
print(f"Mínimo: {valor.min():,.2f}")
print(f"Máximo: {valor.max():,.2f}")
print(f"Desvio padrão: {valor.std():,.2f}")

# b) Média x mediana, Quantidade por item
print(f"Assimetria (skew): {valor.skew():.2f}")
print(vendas["quantidade"].value_counts().sort_index())

# c) Rode describe() nas colunas preco_unitario, quantidade e valor_item.
print(vendas[["preco_unitario", "quantidade", "valor_item"]].describe())

# d) Qual o faturamento total (soma de valor_item)?
print(f"Faturamento total: {valor.sum():,.2f}")

# =====================================================================
# EXERCÍCIO 4 — Distribuição e outliers
# Pergunta: existem vendas fora do padrão?
# =====================================================================

# a) Faça um histograma de valor_item com 30 barras.
#    Dica: sns.histplot(data=vendas, x="valor_item", bins=30)
#    Extra: marque a média e a mediana com plt.axvline(...)

plt.figure(figsize=(9, 4.5))
sns.histplot(data=vendas, x="valor_item", bins=30)
plt.axvline(valor.mean(), color="red", linestyle="--", label=f"Média {valor.mean():.2f}")
plt.axvline(valor.median(), color="black", linestyle="--", label=f"Mediana {valor.median():.2f}")
plt.title("Distribuição do valor dos itens vendidos")
plt.xlabel("Valor do item (preço x quantidade)")
plt.ylabel("Quantidade de itens")
plt.legend()
mostrar_grafico("q1_histograma_valor_item.png")

# b) Encontre os outliers pela regra do IQR. O cálculo dos limites está
#    pronto. Complete o filtro e conte quantas linhas ficam.
#    Confira: limite superior 230,67 e 31 outliers.
# q1, q3 = valor.quantile([0.25, 0.75])
# iqr = q3 - q1
# limite_inferior = q1 - 1.5 * iqr
# limite_superior = q3 + 1.5 * iqr
# print(f"Limites: {limite_inferior:,.2f} a {limite_superior:,.2f}")
# outliers = vendas[(valor < ____) | (valor > ____)]
lim_inf, lim_sup, mascara = outliers_iqr(valor)
print(f"Limite inferior: {lim_inf:,.2f}")        # -77,73 (não existe valor negativo)
print(f"Limite superior: {lim_sup:,.2f}")        # 230,67
print("Outliers:", mascara.sum())                # 31
print(vendas[mascara].sort_values("valor_item", ascending=False)
      [["order_id", "loja", "produto", "preco_unitario", "quantidade", "valor_item"]].head())

# Resposta: olhe as colunas preco_unitario e quantidade dos outliers. Eles
# são erro ou venda legítima? Devem ser apagados?

# c) Faça um boxplot de valor_item. Dica: sns.boxplot(data=vendas, x="valor_item")
plt.figure(figsize=(9, 2.8))
sns.boxplot(data=vendas, x="valor_item")
plt.title("Valor do item — os pontos à direita são os outliers")
plt.xlabel("Valor do item")
mostrar_grafico("q1_boxplot_valor_item.png")

# =====================================================================
# EXERCÍCIO 5 — Comparações: tipo de loja, produtos e meses
# =====================================================================

# a) Crie a coluna tipo_loja (exemplo resolvido) e calcule, por tipo de loja,
#    count, sum, mean e median do valor_item.
#    Dica: vendas.groupby("tipo_loja")["valor_item"].agg([...])
vendas["tipo_loja"] = vendas["loja"].where(vendas["loja"] == "Online", "Física")
por_tipo = vendas.groupby("tipo_loja")["valor_item"].agg(["count", "sum", "mean", "median"])
por_tipo["pct_faturamento"] = por_tipo["sum"] / por_tipo["sum"].sum() * 100
print(por_tipo)
plt.figure(figsize=(7, 4.5))
sns.boxplot(data=vendas, x="tipo_loja", y="valor_item")
plt.title("Valor do item: loja Online x lojas físicas")
plt.xlabel("")
plt.ylabel("Valor do item")
mostrar_grafico("q1_boxplot_tipo_loja.png")

# b) Os 5 produtos que mais faturam e os 3 que menos faturam
por_produto = vendas.groupby("produto")["valor_item"].sum().sort_values(ascending=False)
print(por_produto.head(5))
print(por_produto.tail(3))

# c) Lojas físicas: quem mais e quem menos fatura
fisicas = vendas[vendas["tipo_loja"] == "Física"]
por_loja = fisicas.groupby("loja")["valor_item"].sum().sort_values(ascending=False)
print(por_loja.head(3))
print(por_loja.tail(3))

# d) Faturamento por mês, com gráfico de linha (exemplo resolvido).
#    .dt.to_period("M") transforma a data em ano-mês (2021-02, 2021-03...).
vendas["mes"] = pd.to_datetime(vendas["data_pedido"]).dt.to_period("M")
por_mes = vendas.groupby("mes")["valor_item"].sum()
print(por_mes)
plt.figure(figsize=(10, 4))
por_mes.plot(marker="o")
plt.title("Faturamento mensal (pedidos concluídos)")
plt.xlabel("Mês")
plt.ylabel("Faturamento")
mostrar_grafico("q1_faturamento_mensal.png")

# #####################################################################
# PARTE 3 — QUERY 2: ESTOQUE POR LOJA FÍSICA
# #####################################################################

# =====================================================================
# EXERCÍCIO 6 — Carregar e conhecer a base de estoque
# =====================================================================

# Leia query_02.csv, passe as colunas para minúsculas e mostre formato,
# primeiras linhas, tipos, nulos, duplicadas e a quantidade de lojas e de
# produtos diferentes.

estoque = pd.read_csv(pasta / "query_02.csv")
estoque.columns = estoque.columns.str.lower()

print("Formato:", estoque.shape)
print(estoque.head())
estoque.info()
print("Nulos:", estoque.isnull().sum().sum()) 
print("Duplicadas:", estoque.duplicated().sum())  
print("Lojas:", estoque["loja"].nunique())
print("Produtos:", estoque["produto"].nunique())

# =====================================================================
# EXERCÍCIO 7 — Estatística descritiva e histograma do estoque
# Pergunta: quanto cada loja guarda de cada produto?
# =====================================================================

# a) Média, mediana, mínimo, máximo, moda e total de unidades da coluna estoque.
#    Confira: média 6,08 | mediana 5 | mín 0 | máx 25 | moda 3 | total 3163.

qtd = estoque["estoque"]
print(f"Média:   {qtd.mean():.2f}")
print(f"Mediana: {qtd.median():.2f}") 
print(f"Mínimo:  {qtd.min()}")
print(f"Máximo:  {qtd.max()}")
print(f"Moda:    {qtd.mode()[0]}")
print(f"Desvio padrão: {qtd.std():.2f}")
print(f"Total de unidades: {qtd.sum()}")

# b) Histograma do estoque. Dica: discrete=True deixa uma barra por valor.
plt.figure(figsize=(9, 4.5))
sns.histplot(data=estoque, x="estoque", discrete=True)
plt.title("Distribuição do estoque por produto e loja")
plt.xlabel("Unidades em estoque")
plt.ylabel("Quantidade de registros")
mostrar_grafico("q2_histograma_estoque.png")

# c) Quantos registros têm estoque 0? Em quais lojas há mais zerados?
zerados = estoque[qtd == 0]
print("Registros com estoque 0:", len(zerados))
print(zerados["loja"].value_counts().head(4))
# Resposta: o que significa estoque 0 para o negócio?

# =====================================================================
# EXERCÍCIO 8 — Distribuição geográfica: continente
# Pergunta: o estoque é parecido nos diferentes continentes?
# =====================================================================

# a) O CO não tem país nem continente. Crie a coluna continente com o
#    dicionário abaixo e .map(). Confira se nenhuma loja ficou sem continente.
continente_da_loja = {
    "San Francisco": "América do Norte", "Seattle": "América do Norte",
    "New York City": "América do Norte", "Chicago": "América do Norte",
    "Mexico City": "América do Norte",
    "São Paulo": "América do Sul", "Buenos Aires": "América do Sul",
    "London": "Europa", "Bucharest": "Europa", "Berlin": "Europa",
    "Utrecht": "Europa", "Madrid": "Europa", "Vienna": "Europa",
    "Johannesburg": "África", "Lagos": "África",
    "Mumbai": "Ásia", "New Dehli": "Ásia", "Bejing": "Ásia",
    "Tokyo": "Ásia", "Tel Aviv": "Ásia",
    "Sydney": "Oceania", "Perth": "Oceania",
}
estoque["continente"] = estoque["loja"].map(continente_da_loja)
print("Lojas sem continente:", estoque["continente"].isnull().sum())

# b) Por continente: count, sum, mean, median, min e max do estoque.
por_continente = (estoque.groupby("continente")["estoque"]
                  .agg(["count", "sum", "mean", "median", "min", "max"])
                  .sort_values("sum", ascending=False))
print(por_continente)

# c) Boxplot do estoque por continente (x="continente", y="estoque").
ordem = por_continente.index.tolist()
plt.figure(figsize=(10, 5))
sns.boxplot(data=estoque, x="continente", y="estoque", order=ordem)
plt.title("Estoque por produto, por continente")
plt.xlabel("")
plt.ylabel("Unidades em estoque")
mostrar_grafico("q2_boxplot_continente.png")
# Resposta: algum continente se destaca? Compare a altura das caixas.

# d) Outliers do estoque pela regra do IQR (igual ao exercício 4b).
inf, sup, mascara = outliers_iqr(qtd)
print(f"Limite superior: {sup:.1f}")
print("Outliers:", mascara.sum())   
print(estoque[mascara].sort_values("estoque", ascending=False)
      [["loja", "produto", "estoque"]])

# =====================================================================
# EXERCÍCIO 9 — Comparando as lojas
# =====================================================================

# Quantos produtos diferentes e quantas unidades cada loja tem?

por_loja_estoque = (estoque.groupby("loja")
                    .agg(produtos=("produto", "count"), unidades=("estoque", "sum"))
                    .sort_values("produtos"))
print(por_loja_estoque)
# Resposta: o que você perguntaria ao gestor sobre London?

# =====================================================================
# EXERCÍCIO 10 — Estoque x vendas nas lojas físicas
# Pergunta: quem tem mais estoque vende mais?
# =====================================================================

# 1. Com as vendas das lojas físicas (fisicas), calcule por loja o número de
#    pedidos (nunique de order_id) e o faturamento (soma de valor_item).
print(fisicas)
resumo_vendas = (fisicas.groupby("loja")
                 .agg(pedidos=("order_id", "nunique"), faturamento=("valor_item", "sum")))

# 2. Junte com o resultado do exercício 9 usando .merge(..., on="loja").

comparacao = por_loja_estoque.merge(resumo_vendas, on="loja", how="left")
print(comparacao)
# 3. Calcule a correlação entre unidades e faturamento.
print("Correlação unidades x faturamento:",
      round(comparacao["unidades"].corr(comparacao["faturamento"]), 2))

# 4. Faça um gráfico de dispersão: x = unidades, y = faturamento.

plt.figure(figsize=(8, 5))
sns.scatterplot(data=comparacao, x="unidades", y="faturamento")
for loja, linha in comparacao.iterrows():
    plt.annotate(loja, (linha["unidades"], linha["faturamento"]), fontsize=7,
                 xytext=(3, 3), textcoords="offset points")
plt.title("Lojas físicas: unidades em estoque x faturamento")
plt.xlabel("Unidades em estoque")
plt.ylabel("Faturamento")
mostrar_grafico("desafio_estoque_x_faturamento.png")
