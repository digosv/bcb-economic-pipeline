import requests
import polars as pl
from pathlib import Path
import json

def extrair_serie(codigo: str, data_ini: str, data_fim: str) -> pl.DataFrame:
    url = f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados'
    params = {
        'formato': 'json',
        'dataInicial': data_ini,
        'dataFinal': data_fim
    }
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()

    dados = resp.json()

    folder = Path('data/raw')
    folder.mkdir(parents=True, exist_ok=True)
    name = f"serie_{codigo}_{data_ini.replace('/','-')}_{data_fim.replace('/','-')}.json"
    (folder / name).write_text(
        json.dumps(dados, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return pl.DataFrame(dados)

if __name__ == '__main__':
    df = extrair_serie(1, '01/01/2020', '30/11/2026') # dolar
    print(df)