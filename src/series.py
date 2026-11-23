"""Catálogo das séries do BCB usadas no pipeline.

Chave: código SGS. Valores: metadados que viram coluna na tabela única.
Fontes consultadas: portal de dados abertos do BCB e Quantilica (espelho do SGS).
"""

SERIES: dict[str, dict[str, str]] = {
    "1": {
        "nome": "Dólar comercial (venda)",
        "unidade": "R$/USD",
        "periodicidade": "diária",
    },
    "10813": {
        "nome": "Dólar comercial (compra)",
        "unidade": "R$/USD",
        "periodicidade": "diária",
    },
    "11": {
        "nome": "Selic diária",
        "unidade": "% a.d.",
        "periodicidade": "diária",
    },
    "12": {
        "nome": "CDI diário",
        "unidade": "% a.d.",
        "periodicidade": "diária",
    },
    "432": {
        "nome": "Meta Selic (Copom)",
        "unidade": "% a.a.",
        "periodicidade": "diária",
    },
    "433": {
        "nome": "IPCA (variação mensal)",
        "unidade": "% mensal",
        "periodicidade": "mensal",
    },
}
