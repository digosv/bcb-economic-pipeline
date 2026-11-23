# Testes do transform

## Como rodar

Na raiz do projeto:

```
python tests/test_transform.py
```

Precisa ter `polars` instalado no Python que você usar.

## O que cada teste verifica

| Teste | O que ele checa |
| --- | --- |
| `test_caso_real` | 3 linhas reais da API: nomes das colunas, data em ISO, valor `Float64` |
| `test_serie_vazia_devolve_contrato` | série vazia devolve 0 linhas **com as 6 colunas** |
| `test_linhas_sujas_sao_removidas` | duplicata, data impossível e valor inválido são descartados |

## Resultado esperado agora

O `test_serie_vazia_devolve_contrato` deve passar — a guarda `is_empty()` já está no seu arquivo.

Os outros dois devem falhar. É de propósito: eles apontam o que ainda falta no `transform.py`:

1. Falta `return` antes de `df.with_columns(...)`
2. `alias("nome_sere")` → `alias("nome_serie")`
3. `.alais("periodicidade")` → `.alias("periodicidade")`
4. Falta o bloco 4: `.select(*COLUNAS).drop_nulls().unique(...).sort(...)`
5. `strptime` e `cast(Float64)` sem `strict=False` derrubam a série inteira com linha suja

Corrija um de cada vez e rode de novo. O traceback é o seu professor.
