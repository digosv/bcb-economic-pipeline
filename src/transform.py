
import polars as pl


COLUNAS = [
    "codigo_serie",
    "nome_serie",
    "unidade",
    "periodicidade",
    "data_referencia",
    "valor",
]

SCHEMA = {
    "codigo_serie": pl.String,
    "nome_serie": pl.String,
    "unidade": pl.String,
    "periodicidade": pl.String,
    "data_referencia": pl.String,
    "valor": pl.Float64,
}

def transform_data(df, codigo, nome, unidade, periodicidade):

    if df.is_empty():
        return pl.DataFrame(schema=SCHEMA)

    return (
        df.with_columns(
            pl.col("data")
            .str.strptime(pl.Date, format="%d/%m/%Y", strict=False)
            .dt.strftime('%Y-%m-%d')
            .alias("data_referencia"),
            pl.col("valor")
            .cast(pl.String)
            .str.replace(',', '.')
            .cast(pl.Float64, strict=False)
            .alias("valor"),
    
            pl.lit(codigo).alias("codigo_serie"),
            pl.lit(nome).alias("nome_serie"),
            pl.lit(unidade).alias("unidade"),
            pl.lit(periodicidade).alias("periodicidade")
        ).select(*COLUNAS)
        .drop_nulls()
        .unique(subset=["codigo_serie", "data_referencia"], keep="last")
        .sort("data_referencia")
        )

