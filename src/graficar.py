"""Genera las figuras del análisis de inflación."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
PROCESADOS = RAIZ / "data" / "processed"
FIGURAS = RAIZ / "figures"

COMPONENTES = {
    "mercancias": ("Mercancías", "#257de0"),
    "servicios": ("Servicios", "#f47230"),
    "agropecuarios": ("Agropecuarios", "#00b894"),
    "energeticos_tarifas": ("Energéticos y tarifas", "#f2a600"),
}


def leer(nombre):
    return pd.read_csv(PROCESADOS / nombre, index_col="fecha", parse_dates=True)


def guardar(fig, ax, titulo, etiqueta_y, archivo):
    ax.set_title(titulo, loc="left")
    ax.set_ylabel(etiqueta_y)
    ax.axhline(0, color="#666666", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.08))
    fig.text(0.01, 0.01, "Fuente: elaboración propia con datos de INEGI (vía SIE de Banxico).",
             fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIGURAS / archivo, dpi=160)
    plt.close(fig)


def main():
    FIGURAS.mkdir(exist_ok=True)
    anual = leer("inflacion_anual.csv").loc["2018-01-01":]
    contrib = leer("contribuciones_anuales.csv")

    # Figura 1: contribuciones apiladas (positivas hacia arriba, negativas hacia abajo)
    fig, ax = plt.subplots(figsize=(11, 6))
    base_pos = pd.Series(0.0, index=contrib.index)
    base_neg = pd.Series(0.0, index=contrib.index)
    for columna, (etiqueta, color) in COMPONENTES.items():
        valores = contrib[columna]
        base = base_pos.where(valores >= 0, base_neg)
        ax.bar(contrib.index, valores, bottom=base, width=25, color=color, label=etiqueta)
        base_pos += valores.clip(lower=0)
        base_neg += valores.clip(upper=0)
    ax.plot(anual.index, anual["general"], color="#191919", linewidth=2, label="Inflación general")
    guardar(fig, ax, "Contribuciones a la inflación anual en México",
            "Puntos porcentuales", "contribuciones.png")

    # Figura 2: general, subyacente y no subyacente
    fig, ax = plt.subplots(figsize=(11, 6))
    for columna, etiqueta, color in [("general", "General", "#191919"),
                                     ("subyacente", "Subyacente", "#257de0"),
                                     ("no_subyacente", "No subyacente", "#f47230")]:
        ax.plot(anual.index, anual[columna], color=color, linewidth=2, label=etiqueta)
    ax.axhline(3, color="#666666", linestyle="--", linewidth=1, label="Objetivo de Banxico (3%)")
    guardar(fig, ax, "Inflación anual en México", "Por ciento", "inflacion_anual.png")

    print("Figuras guardadas en figures/")


if __name__ == "__main__":
    main()
