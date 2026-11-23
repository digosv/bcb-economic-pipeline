from extract import extrair_serie
from series import SERIES
from transform import transform_data
import polars as pl
import requests

def montar_tabela(data_ini, data_fim):
    partes = []

    for codigo, meta in SERIES.items():
        try:  
            bruto = extrair_serie(codigo, data_ini, data_fim)
        except requests.RequestException as e:
            raise RuntimeError(f"Série {codigo} falhou: {e}") from e
        limpo = transform_data(
            bruto, 
            codigo=codigo,
            nome=meta["nome"],
            unidade=meta["unidade"],
            periodicidade=meta["periodicidade"],
            )
        partes.append(limpo)

    return pl.concat(partes, how="vertical")


if __name__ == '__main__':
    tabela = montar_tabela('20/04/2026', '22/11/2026')
    print(tabela)