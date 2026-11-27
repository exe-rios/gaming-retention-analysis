"""
Módulo de auditoría y limpieza de datos (ETL) para la encuesta de hábitos,
retención y abandono en videojuegos (ITEC El Molino, Esperanza, Santa Fe).

Detecta y corrige dos problemas reales encontrados en el dataset consolidado:
1. Duplicados por mayúsculas/minúsculas en `frecuencia` y `modo_juego`.
2. Desfasaje de columnas en exactamente 170 registros provenientes de una
   variante del formulario que incluía una pregunta adicional sobre dedicación
   de tiempo, desplazando `motivo_continuidad` hacia `motivo_abandono`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "Encuestas_tp_2025.final.xlsx"
CLEAN_DATA_PATH = PROJECT_ROOT / "data" / "clean" / "encuestas_clean.csv"
QUALITY_REPORT_PATH = PROJECT_ROOT / "data" / "clean" / "quality_report.json"

COLUMN_NAMES = [
    "rango_edad",
    "genero",
    "anios_jugando",
    "plataforma",
    "genero_videojuego",
    "frecuencia",
    "horas_por_dia",
    "motivo_continuidad",
    "motivo_abandono",
    "modo_juego",
]

# Valores de una pregunta adicional de dedicación temporal que quedaron
# desplazados a la columna `motivo_continuidad` en 170 registros.
DEDICACION_TIEMPO_VALUES = {
    "No, dedico más tiempo a otras actividades",
    "Sí, dedico más tiempo a los videojuegos",
    "Depende del fin de semana",
}

FRECUENCIA_MAP = {
    "diariamente": "Diariamente",
    "varias veces a la semana": "Varias veces a la semana",
    "una vez a la semana": "Una vez a la semana",
    "varias veces al mes": "Varias veces al mes",
    "raramente": "Raramente",
}

MODO_JUEGO_MAP = {
    "multiplayer": "Multiplayer",
    "singleplayer": "Singleplayer",
}

TEXT_FIXES = {
    "Problemas técnicos(bug, lag)": "Problemas técnicos (bug, lag)",
    "Gráficos - estética": "Gráficos y estética",
    "Personalización de personajes y juego": "Personalización",
}


def clean_dataset(raw_path: Path = RAW_DATA_PATH) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Carga, audita y limpia el dataset original de la encuesta."""
    df_raw = pd.read_excel(raw_path)
    if df_raw.shape[1] != len(COLUMN_NAMES):
        raise ValueError(
            f"Se esperaban {len(COLUMN_NAMES)} columnas, se encontraron {df_raw.shape[1]}."
        )

    df = df_raw.copy()
    df.columns = COLUMN_NAMES

    # Limpieza básica de espacios en blanco
    for col in df.columns:
        df[col] = df[col].astype(str).str.strip()

    # Métricas ANTES de la limpieza para el reporte de auditoría
    frecuencia_raw_counts = df["frecuencia"].value_counts().to_dict()
    modo_raw_counts = df["modo_juego"].value_counts().to_dict()

    # 1. Normalización de mayúsculas/minúsculas en frecuencia y modo_juego
    frecuencia_normalizadas = int(
        (df["frecuencia"] != df["frecuencia"].str.lower().map(FRECUENCIA_MAP)).sum()
    )
    df["frecuencia"] = df["frecuencia"].str.lower().map(FRECUENCIA_MAP)

    modo_normalizados = int(
        (df["modo_juego"] != df["modo_juego"].str.lower().map(MODO_JUEGO_MAP)).sum()
    )
    df["modo_juego"] = df["modo_juego"].str.lower().map(MODO_JUEGO_MAP)

    # Limpieza menor de puntos finales inconsistentes en rangos
    df["anios_jugando"] = df["anios_jugando"].str.rstrip(".")
    df["horas_por_dia"] = df["horas_por_dia"].str.rstrip(".")

    # 2. Detección y recuperación de los 170 registros con columnas desplazadas
    shifted_mask = df["motivo_continuidad"].isin(DEDICACION_TIEMPO_VALUES)
    shifted_count = int(shifted_mask.sum())

    df["registro_desplazado"] = shifted_mask
    df["dedicacion_tiempo"] = pd.NA
    df.loc[shifted_mask, "dedicacion_tiempo"] = df.loc[shifted_mask, "motivo_continuidad"]
    df.loc[shifted_mask, "motivo_continuidad"] = df.loc[shifted_mask, "motivo_abandono"]
    df.loc[shifted_mask, "motivo_abandono"] = pd.NA

    # 3. Estandarización tipográfica de etiquetas
    df["motivo_continuidad"] = df["motivo_continuidad"].replace(TEXT_FIXES)
    df["motivo_abandono"] = df["motivo_abandono"].replace(TEXT_FIXES)

    # Orden lógico de columnas finales
    ordered_cols = [
        "rango_edad",
        "genero",
        "anios_jugando",
        "plataforma",
        "genero_videojuego",
        "frecuencia",
        "horas_por_dia",
        "modo_juego",
        "motivo_continuidad",
        "motivo_abandono",
        "dedicacion_tiempo",
        "registro_desplazado",
    ]
    df = df[ordered_cols]

    report: dict[str, Any] = {
        "total_registros": int(len(df)),
        "columnas_originales": len(COLUMN_NAMES),
        "columnas_finales": len(ordered_cols),
        "frecuencia_normalizados": frecuencia_normalizadas,
        "modo_juego_normalizados": modo_normalizados,
        "registros_desplazados_recuperados": shifted_count,
        "porcentaje_desplazados": round((shifted_count / len(df)) * 100, 2),
        "motivo_continuidad_validos": int(df["motivo_continuidad"].notna().sum()),
        "motivo_abandono_validos": int(df["motivo_abandono"].notna().sum()),
        "frecuencia_antes": frecuencia_raw_counts,
        "frecuencia_despues": df["frecuencia"].value_counts().to_dict(),
        "modo_juego_antes": modo_raw_counts,
        "modo_juego_despues": df["modo_juego"].value_counts().to_dict(),
    }

    return df, report


def save_clean_outputs(
    df: pd.DataFrame,
    report: dict[str, Any],
    clean_path: Path = CLEAN_DATA_PATH,
    report_path: Path = QUALITY_REPORT_PATH,
) -> None:
    """Guarda el CSV depurado y el reporte JSON de auditoría de calidad."""
    clean_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(clean_path, index=False, encoding="utf-8-sig")
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def main() -> None:
    df_clean, report = clean_dataset()
    save_clean_outputs(df_clean, report)
    print("=== AUDITORÍA Y LIMPIEZA COMPLETADA ===")
    print(f"Total registros: {report['total_registros']}")
    print(f"Normalizados en frecuencia: {report['frecuencia_normalizados']}")
    print(f"Normalizados en modo_juego: {report['modo_juego_normalizados']}")
    print(
        f"Registros desplazados recuperados: {report['registros_desplazados_recuperados']} "
        f"({report['porcentaje_desplazados']}%)"
    )
    print(f"Motivo continuidad válidos: {report['motivo_continuidad_validos']}")
    print(f"Motivo abandono válidos: {report['motivo_abandono_validos']}")
    print(f"CSV guardado en: {CLEAN_DATA_PATH}")


if __name__ == "__main__":
    main()
