"""
Generación automatizada de gráficos de alta resolución (300 DPI) y métricas
resumidas a partir del dataset limpio (`data/clean/encuestas_clean.csv`).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")  # Backend no interactivo para generación reproducible

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.clean_data import CLEAN_DATA_PATH, PROJECT_ROOT, QUALITY_REPORT_PATH

CHARTS_DIR = PROJECT_ROOT / "outputs" / "charts"
SUMMARY_PATH = PROJECT_ROOT / "outputs" / "summary_metrics.json"

AGE_ORDER = [
    "10 años o menos",
    "11-15 años",
    "16-20 años",
    "21-25 años",
    "26-30 años",
    "Más de 30 años",
]

MAIN_PLATFORMS = ["PC", "Consola", "Móvil"]


def configure_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 300,
            "axes.edgecolor": "#cbd5e1",
            "axes.linewidth": 0.9,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 10.5,
            "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
        }
    )


def save_fig(fig: plt.Figure, filename: str) -> Path:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = CHARTS_DIR / filename
    fig.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


def chart_plataformas_y_modo(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # 1A: Plataformas
    plat_counts = df["plataforma"].value_counts()
    plat_main = plat_counts.reindex(MAIN_PLATFORMS).fillna(0).astype(int)
    otros = int(plat_counts.drop(MAIN_PLATFORMS, errors="ignore").sum())
    if otros > 0:
        plat_main["Otras (Todas/Ninguno)"] = otros

    colors_plat = ["#2563eb", "#0ea5e9", "#10b981", "#94a3b8"][: len(plat_main)]
    bars = axes[0].bar(plat_main.index, plat_main.values, color=colors_plat, width=0.6)
    axes[0].set_title("Plataforma principal de juego (n = 558)")
    axes[0].set_ylabel("Cantidad de jugadores")
    axes[0].set_ylim(0, plat_main.max() * 1.18)
    for bar in bars:
        val = int(bar.get_height())
        pct = (val / len(df)) * 100
        axes[0].text(
            bar.get_x() + bar.get_width() / 2,
            val + 5,
            f"{val}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#0f172a",
        )

    # 1B: Modo de juego (ya normalizado)
    modo_counts = df["modo_juego"].value_counts()
    colors_modo = ["#4f46e5", "#f59e0b"]
    bars2 = axes[1].bar(modo_counts.index, modo_counts.values, color=colors_modo, width=0.5)
    axes[1].set_title("Preferencia de modo de juego (datos normalizados)")
    axes[1].set_ylabel("Cantidad de jugadores")
    axes[1].set_ylim(0, modo_counts.max() * 1.18)
    for bar in bars2:
        val = int(bar.get_height())
        pct = (val / len(df)) * 100
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            val + 7,
            f"{val}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#0f172a",
        )

    fig.suptitle(
        "Perfil de Consumo: Plataformas y Modo de Juego",
        fontsize=15,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    save_fig(fig, "01_plataformas_y_modo.png")


def chart_impacto_limpieza(report: dict[str, Any]) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))

    # Antes vs Después en Frecuencia
    freq_order = [
        "Diariamente",
        "Varias veces a la semana",
        "Una vez a la semana",
        "Raramente",
        "Varias veces al mes",
    ]
    antes = [report["frecuencia_antes"].get(k, 0) for k in freq_order]
    despues = [report["frecuencia_despues"].get(k, 0) for k in freq_order]

    y = range(len(freq_order))
    height = 0.36
    axes[0].barh([i + height / 2 for i in y], antes, height=height, label="Sin normalizar (solo mayúscula)", color="#cbd5e1")
    axes[0].barh([i - height / 2 for i in y], despues, height=height, label="Normalizado (unificado)", color="#2563eb")
    axes[0].set_yticks(list(y))
    axes[0].set_yticklabels(freq_order)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Cantidad de respuestas")
    axes[0].set_title("Impacto de normalizar casing en Frecuencia")
    axes[0].legend(loc="lower right", fontsize=8.5)
    axes[0].set_xlim(0, max(despues) * 1.18)
    for i, (a, d) in enumerate(zip(antes, despues)):
        diff = d - a
        axes[0].text(d + 2.5, i - height / 2, f"{d} (+{diff})", va="center", fontsize=8.8, fontweight="bold", color="#1e3a8a")

    # Recuperación de los 170 registros desplazados
    categorias = [
        "Continuidad\n(sin depurar)",
        "Continuidad\n(recuperado)",
        "Abandono\n(contaminado)",
        "Abandono\n(válido limpio)",
    ]
    valores = [
        report["total_registros"] - report["registros_desplazados_recuperados"],
        report["motivo_continuidad_validos"],
        report["total_registros"],
        report["motivo_abandono_validos"],
    ]
    colores = ["#94a3b8", "#10b981", "#f87171", "#2563eb"]
    bars = axes[1].bar(categorias, valores, color=colores, width=0.58)
    axes[1].set_title("Corrección del desfasaje de columnas (170 filas)")
    axes[1].set_ylabel("Registros")
    axes[1].set_ylim(0, 640)
    for bar, val in zip(bars, valores):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            val + 10,
            f"n = {val}",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#0f172a",
        )

    fig.suptitle(
        "Auditoría de Calidad de Datos: Antes vs. Después del Pipeline Python",
        fontsize=14.5,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    save_fig(fig, "02_impacto_limpieza.png")


def chart_motivos_continuidad(df: pd.DataFrame) -> None:
    counts = df["motivo_continuidad"].value_counts()
    total = int(counts.sum())

    fig, ax = plt.subplots(figsize=(10.5, 5.5))
    palette = sns.color_palette("Blues_r", n_colors=len(counts))
    bars = ax.barh(counts.index, counts.values, color=palette)
    ax.invert_yaxis()
    ax.set_title(f"Principales factores que motivan a continuar jugando (n = {total} recuperados)")
    ax.set_xlabel("Cantidad de jugadores")
    ax.set_xlim(0, counts.max() * 1.2)

    for bar, val in zip(bars, counts.values):
        pct = (val / total) * 100
        ax.text(
            val + 3,
            bar.get_y() + bar.get_height() / 2,
            f"{val} ({pct:.1f}%)",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color="#0f172a",
        )

    plt.tight_layout()
    save_fig(fig, "03_motivos_continuidad.png")


def chart_motivos_abandono(df: pd.DataFrame) -> None:
    valid = df["motivo_abandono"].dropna()
    counts = valid.value_counts()
    total = int(counts.sum())

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    palette = sns.color_palette("Reds_r", n_colors=len(counts))
    bars = ax.barh(counts.index, counts.values, color=palette)
    ax.invert_yaxis()
    ax.set_title(f"Principales factores de abandono / churn (n = {total} respuestas válidas)")
    ax.set_xlabel("Cantidad de jugadores")
    ax.set_xlim(0, counts.max() * 1.2)

    for bar, val in zip(bars, counts.values):
        pct = (val / total) * 100
        ax.text(
            val + 2.5,
            bar.get_y() + bar.get_height() / 2,
            f"{val} ({pct:.1f}%)",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color="#0f172a",
        )

    plt.tight_layout()
    save_fig(fig, "04_motivos_abandono.png")


def chart_continuidad_por_plataforma(df: pd.DataFrame) -> None:
    sub = df[df["plataforma"].isin(MAIN_PLATFORMS)]
    ct = pd.crosstab(sub["motivo_continuidad"], sub["plataforma"])
    ct = ct.loc[ct.sum(axis=1).sort_values(ascending=False).index, MAIN_PLATFORMS]

    # Porcentaje dentro de cada plataforma para comparación justa
    ct_pct = ct.div(ct.sum(axis=0), axis=1) * 100

    fig, ax = plt.subplots(figsize=(11.5, 6))
    ct_pct.plot(kind="bar", ax=ax, color=["#2563eb", "#0ea5e9", "#10b981"], width=0.75)
    ax.set_title("Factores de continuidad por plataforma (% dentro de cada plataforma)")
    ax.set_xlabel("Motivo de continuidad")
    ax.set_ylabel("Porcentaje de jugadores (%)")
    ax.set_ylim(0, ct_pct.values.max() * 1.18)
    plt.xticks(rotation=30, ha="right")
    ax.legend(title="Plataforma")

    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f%%", fontsize=8, padding=2)

    plt.tight_layout()
    save_fig(fig, "05_continuidad_por_plataforma.png")


def chart_abandono_por_edad(df: pd.DataFrame) -> None:
    valid = df.dropna(subset=["motivo_abandono"]).copy()
    ct = pd.crosstab(valid["rango_edad"], valid["motivo_abandono"])
    ct = ct.reindex(AGE_ORDER).fillna(0).astype(int)
    # Ordenar columnas por frecuencia global
    col_order = ct.sum(axis=0).sort_values(ascending=False).index
    ct = ct[col_order]

    fig, ax = plt.subplots(figsize=(11.5, 5.8))
    sns.heatmap(
        ct,
        annot=True,
        fmt="d",
        cmap="YlOrRd",
        linewidths=0.6,
        linecolor="white",
        cbar_kws={"label": "Cantidad de jugadores"},
        ax=ax,
    )
    ax.set_title("Mapa de calor: Motivos de abandono según rango etario (n = 388)")
    ax.set_xlabel("Motivo de abandono")
    ax.set_ylabel("Rango de edad")
    plt.xticks(rotation=25, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    save_fig(fig, "06_abandono_por_edad.png")


def build_summary_metrics(df: pd.DataFrame, report: dict[str, Any]) -> dict[str, Any]:
    valid_abandono = df["motivo_abandono"].dropna()
    return {
        "n_total": int(len(df)),
        "n_continuidad_validos": int(df["motivo_continuidad"].notna().sum()),
        "n_abandono_validos": int(len(valid_abandono)),
        "calidad_datos": {
            "frecuencia_normalizados": report["frecuencia_normalizados"],
            "modo_juego_normalizados": report["modo_juego_normalizados"],
            "registros_desplazados_recuperados": report["registros_desplazados_recuperados"],
        },
        "plataformas": df["plataforma"].value_counts().to_dict(),
        "modo_juego": df["modo_juego"].value_counts().to_dict(),
        "frecuencia": df["frecuencia"].value_counts().to_dict(),
        "genero": df["genero"].value_counts().to_dict(),
        "rango_edad": df["rango_edad"].value_counts().reindex(AGE_ORDER).to_dict(),
        "top_continuidad": df["motivo_continuidad"].value_counts().to_dict(),
        "top_abandono": valid_abandono.value_counts().to_dict(),
    }


def main() -> None:
    configure_style()
    df = pd.read_csv(CLEAN_DATA_PATH)
    report = json.loads(QUALITY_REPORT_PATH.read_text(encoding="utf-8"))

    chart_plataformas_y_modo(df)
    chart_impacto_limpieza(report)
    chart_motivos_continuidad(df)
    chart_motivos_abandono(df)
    chart_continuidad_por_plataforma(df)
    chart_abandono_por_edad(df)

    summary = build_summary_metrics(df, report)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"=== 6 GRÁFICOS GENERADOS EN: {CHARTS_DIR} ===")
    print(f"=== MÉTRICAS GUARDADAS EN: {SUMMARY_PATH} ===")


if __name__ == "__main__":
    main()
