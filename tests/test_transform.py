"""Testes do transform. Roda com: python tests/test_transform.py"""

import sys
import unittest
from pathlib import Path

import polars as pl

# Garante que a raiz do projeto entre no sys.path, mesmo rodando de dentro de tests/.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.transform import transform_data  # noqa: E402


class TestTransformData(unittest.TestCase):
    def setUp(self):
        self.meta = {
            "codigo": "1",
            "nome": "Dólar comercial (venda)",
            "unidade": "R$/USD",
            "periodicidade": "diária",
        }
        self.colunas = [
            "codigo_serie",
            "nome_serie",
            "unidade",
            "periodicidade",
            "data_referencia",
            "valor",
        ]

    def test_caso_real(self):
        """3 linhas reais da API: valida nome das colunas, data ISO e valor Float64."""
        bruto = pl.DataFrame([
            {"data": "17/11/2026", "valor": "5.7851"},
            {"data": "18/11/2026", "valor": "5.8102"},
            {"data": "19/11/2026", "valor": "5.8889"},
        ])

        limpo = transform_data(bruto, **self.meta)

        self.assertIsInstance(limpo, pl.DataFrame)
        self.assertEqual(limpo.columns, self.colunas)
        self.assertEqual(limpo.height, 3)
        self.assertEqual(limpo["data_referencia"].to_list()[0], "2026-11-17")
        self.assertEqual(limpo.schema["valor"], pl.Float64)
        self.assertAlmostEqual(limpo["valor"].to_list()[0], 5.7851)

    def test_serie_vazia_devolve_contrato(self):
        """API vazia: tem que devolver 0 linhas, mas com as 6 colunas certas."""
        limpo = transform_data(pl.DataFrame(), **self.meta)

        self.assertTrue(limpo.is_empty())
        self.assertEqual(limpo.columns, self.colunas)

    def test_linhas_sujas_sao_removidas(self):
        """Duplicata + data impossível + valor inválido: sobra só 1 linha."""
        bruto = pl.DataFrame([
            {"data": "06/11/2026", "valor": "5.5013"},  # válida
            {"data": "06/11/2026", "valor": "5.6000"},  # duplicata
            {"data": "31/02/2026", "valor": "5.5013"},  # data impossível
            {"data": "07/11/2026", "valor": "abc"},     # valor inválido
        ])

        limpo = transform_data(bruto, **self.meta)

        self.assertEqual(limpo.height, 1)
        self.assertEqual(limpo["data_referencia"].to_list(), ["2026-11-06"])
        self.assertAlmostEqual(limpo["valor"].to_list()[0], 5.6000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
