from extract import extrair_serie
from series import SERIES
from transform import transform_data
import polars as pl
import requests
from pathlib import Path
from database import import_data
from database import execute_query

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

def sql():

    pasta = Path(__file__).resolve().parent / "sql"
    querys = [
        pasta / "00_ddl.sql",
        pasta / "dim_serie.sql",
        pasta / "dim_calendario.sql",
        pasta / "fato_economic.sql",
    ]

    for item in querys:
        execute_query(item)

    print("ok")


if __name__ == '__main__':
    tabela = montar_tabela('01/01/2021', '31/12/2026')
    print(tabela)
    import_data(tabela)
    sql()