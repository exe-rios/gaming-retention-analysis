"""Pruebas automatizadas (unittest, compatibles también con pytest) para el pipeline ETL."""

import unittest

from src.clean_data import DEDICACION_TIEMPO_VALUES, clean_dataset


class TestGamingRetentionPipeline(unittest.TestCase):
    def test_row_count_preserved(self):
        df, report = clean_dataset()
        self.assertEqual(len(df), 558)
        self.assertEqual(report["total_registros"], 558)

    def test_casing_normalized_completely(self):
        df, report = clean_dataset()
        self.assertEqual(report["frecuencia_normalizados"], 45)
        self.assertEqual(report["modo_juego_normalizados"], 45)
        self.assertEqual(set(df["modo_juego"].unique()), {"Multiplayer", "Singleplayer"})
        self.assertEqual(
            set(df["frecuencia"].unique()),
            {
                "Diariamente",
                "Varias veces a la semana",
                "Una vez a la semana",
                "Varias veces al mes",
                "Raramente",
            },
        )
        self.assertEqual(int((df["frecuencia"] == "Diariamente").sum()), 168)

    def test_shifted_rows_recovered_cleanly(self):
        df, report = clean_dataset()
        self.assertEqual(report["registros_desplazados_recuperados"], 170)
        self.assertEqual(int(df["motivo_continuidad"].notna().sum()), 558)
        self.assertEqual(int(df["motivo_abandono"].notna().sum()), 388)
        self.assertFalse(df["motivo_continuidad"].isin(DEDICACION_TIEMPO_VALUES).any())

        expected_churn = {
            "Juego repetitivo y aburrido",
            "Problemas técnicos (bug, lag)",
            "Cambio de intereses",
            "Falta de actualización",
            "Toxicidad en la comunidad",
            "Dificultad excesiva",
        }
        self.assertEqual(set(df["motivo_abandono"].dropna().unique()), expected_churn)


if __name__ == "__main__":
    unittest.main()
