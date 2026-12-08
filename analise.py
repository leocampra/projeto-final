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


