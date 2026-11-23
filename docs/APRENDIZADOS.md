# Caderno de aprendizados — bcb-economic-pipeline

Este arquivo é pra **reler**, não é documentação de entrega. É o rastro do que eu entendi
fazendo. Se bater dúvida daqui a uma semana, começa por aqui.

Atualizado em: 2026-11-22

---

## 1. Decisões que já estão fechadas

| Tema        | Decisão                                                                                     | Por quê                                                                                                         |
| ----------- | ------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| Banco       | SQLite como default; SQL Server opcional via `DB_URL`                                       | Quem clonar roda sem configurar nada. SQL Server continua sendo meu diferencial, mas não pode ser pré-requisito |
| Onde tratar | Em Python, **antes** de gravar na tabela final                                              | Transformação em Python funciona igual nos dois bancos. `CONVERT(..., 103)` e `MERGE` prenderiam num só         |
| Raw         | Guardar o JSON original antes de transformar                                                | Daqui a 3 meses eu consigo responder "de onde veio esse número" e reprocessar sem API no ar                     |
| Tabela      | Fato `codigo_serie + data_referencia + valor`, mais dimensão com nome/unidade/periodicidade | Chave natural funciona em qualquer banco; `periodicidade` impede média de `% ao dia` com `% ao ano`             |
| SQL         | Evitar `ON CONFLICT`, `MERGE`, `TOP`                                                        | São específicos de dialeto. `DELETE` + `INSERT` em transação serve para os dois                                 |

---

## 2. Séries do BCB que eu usei

| Código | Série                    | Unidade  | Frequência |
| ------ | ------------------------ | -------- | ---------- |
| 1      | Dólar comercial (venda)  | R$/USD   | diária     |
| 10813  | Dólar comercial (compra) | R$/USD   | diária     |
| 11     | Selic diária             | % a.d.   | diária     |
| 12     | CDI diário               | % a.d.   | diária     |
| 432    | Meta Selic (Copom)       | % a.a.   | diária     |
| 433    | IPCA — variação mensal   | % mensal | mensal     |

Armadilhas que quase me pegaram:

- **Código 1 é câmbio, não CDI.** Os valores ~5,7 são dólar.
- **Código 432 é Meta Selic, não IPCA.** Confundi isso num primeiro momento.
- **Código 433 é variação mensal, não acumulado 12 meses.** Um site terceirizado dizia o contrário; a API devolveu `0,14` em outubro, que é a variação do mês.
- **Código 135 descartei.** Veio `8206523,57` em 1995 — não é IPCA.
- Desde **26/03/2025** o BCB limita JSON/CSV de séries diárias: filtro de data obrigatório e **janela máxima de 10 anos**. Nunca pedir "histórico todo" de uma vez.

---

## 3. A estrutura do transform (4 blocos)

O transform é uma **função pura**: entra DataFrame, sai DataFrame. Sem `requests`, sem `print`, sem banco.

### Bloco 1 — o destino

```python
COLUNAS = ["codigo_serie", "nome_serie", "unidade",
           "periodicidade", "data_referencia", "valor"]
SCHEMA = { ... mesmas colunas com pl.String / pl.Float64 ... }
```

Escrevo o formato final **antes** do código. Toda série tem que devolver as mesmas colunas,
porque o `pl.concat(how="vertical")` do pipeline exige schema idêntico.

### Bloco 2 — a guarda

```python
if df.is_empty():
    return pl.DataFrame(schema=SCHEMA)
```

A API pode devolver `[]`. Nesse caso o DataFrame vem com 0 linhas **e 0 colunas**, e o
`pl.col("data")` do bloco 3 estouraria. Devolver com `schema=SCHEMA` é entregar a ficha
em branco no formato certo.

### Bloco 3 — a conversão

```python
pl.col("data").str.strptime(pl.Date, format="%d/%m/%Y", strict=False)
              .dt.strftime("%Y-%m-%d").alias("data_referencia")
pl.col("valor").cast(pl.String).str.replace(",", ".")
                .cast(pl.Float64, strict=False).alias("valor")
pl.lit(codigo).alias("codigo_serie")
```

- `format="%d/%m/%Y"` explícito: `01/02/2026` é ambíguo, nunca deixar adivinhar.
- `.str` é o namespace de **texto** do Polars; `.dt` é o de **data**. Não é a função `str()` do Python.
- ISO (`YYYY-MM-DD`) ordena como texto e funciona em SQLite e SQL Server.
- `strict=False`: dado inválido vira `null` em vez de derrubar a série inteira.

### Bloco 4 — a limpeza

```python
.select(*COLUNAS)                                        # 1. fixa ordem e nomes
.drop_nulls()                                            # 2. tira linha quebrada
.unique(subset=["codigo_serie", "data_referencia"],
        keep="last")                                     # 3. dedupe pela chave
.sort("data_referencia")                                 # 4. saída previsível
```

**Erro clássico:** dedupear só por `data_referencia` apaga as outras 5 séries do mesmo dia.
A chave é sempre **série + data**.

---

## 4. O que o Polars me ensinou

| Coisa                 | Lição                                                           |
| --------------------- | --------------------------------------------------------------- |
| `strict=False`        | Dado vem de fora. Uma linha suja não pode matar as outras 1.700 |
| `.str` / `.dt`        | São caixas de ferramentas por tipo, não conversões              |
| `pl.concat(vertical)` | Todos os DataFrames precisam ter as mesmas colunas e tipos      |
| `is_empty()`          | Mais legível que `df.height == 0`                               |
| `keep="last"`         | Em caso de duplicata, fico com a última ocorrência              |

---

## 5. Testes

Rodo com:

```
python tests\test_transform.py
```

Três casos:

1. **caso real** — 3 linhas da API, valida colunas, data ISO e `Float64`
2. **série vazia** — devolve 0 linhas com as 6 colunas
3. **linhas sujas** — duplicata + data impossível + valor inválido → sobra 1

As duas linhas de `sys.path.insert(...)` no teste existem porque, ao rodar
`python tests\test_transform.py`, o Python só procura módulos dentro de `tests/`.
Sem colocar a raiz no caminho, o `from src.transform import ...` daria `ModuleNotFoundError`.

**Traceback é professor.** Corrigir um erro por vez e rodar de novo foi mais eficiente do que
tentar acertar tudo de uma vez.

---

## 6. Erros que eu cometi e o que me ensinaram

| Erro                                       | Causa                                           | Lição                                                                  |
| ------------------------------------------ | ----------------------------------------------- | ---------------------------------------------------------------------- |
| Função devolvia `None`                     | Faltou `return` antes de `df.with_columns(...)` | O teste de tipo pega na hora                                           |
| `nome_sere`                                | Digitei errado o alias                          | O teste que compara `columns` com `COLUNAS` pega                       |
| `.alais(...)`                              | Digitei errado o método                         | Traceback direto                                                       |
| `InvalidOperationError` em `31/02/2026`    | `strptime` sem `strict=False`                   | Polars parou tudo por causa de 1 valor em 4. Daí veio o `strict=False` |
| `ModuleNotFoundError: requests` no VS Code | Interpretador 3.15 do `uv` selecionado          | Usar `.venv` e selecionar ele no VS Code                               |

---

## 7. Próximos passos

- [x] Confirmar que os 3 testes passaram depois do `strict=False`
- [ ] Guardar o bruto em `data/raw/` antes de transformar
- [ ] Escrever o `load.py`: `DELETE` da janela + `INSERT` em transação, chave `código + data`
- [ ] Criar `requirements.txt` com `requests` e `polars`
- [ ] README com ADR explicando SQLite vs SQL Server

---

## Registro do dia 2026-11-22

Comecei o projeto com o `extract.py`, puxando só o código 1 achando que era CDI — era dólar.
Aprendi a confirmar metadado antes de rotular série. Definimos SQLite como default e as 6
séries do catálogo. Escrevi o `transform.py` pela primeira vez, errei o `return` e dois aliases,
e os testes que criei mostraram um por um. O último erro foi o `31/02/2026`, que me ensinou
de verdade por que `strict=False` existe. Agora o caderno tá aqui pra eu não esquecer.
