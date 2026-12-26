"""Aproxima la contribución de cada componente a la inflación anual."""
from pathlib import Path

import pandas as pd

PROCESADOS = Path(__file__).resolve().parent.parent / "data" / "processed"

# Fuente: INEGI, Actualización del INPC 2024
PESOS_2018 = {"mercancias": 39.22, "servicios": 36.33,
              "agropecuarios": 10.22, "energeticos_tarifas": 14.23}
PESOS_2024 = {"mercancias": 37.53, "servicios": 39.21,
              "agropecuarios": 10.66, "energeticos_tarifas": 12.60}


def main():
    anual = pd.read_csv(PROCESADOS / "inflacion_anual.csv",
                        index_col="fecha", parse_dates=True).loc["2018-01-01":]

    contrib = pd.DataFrame(index=anual.index)
    for nombre in PESOS_2018:
        peso = pd.Series(PESOS_2018[nombre], index=anual.index)
        peso.loc["2024-08-01":] = PESOS_2024[nombre]
        contrib[nombre] = peso * anual[nombre] / 100

    # Diferencia entre el dato oficial y la suma aproximada
    contrib["residuo"] = anual["general"] - contrib.sum(axis=1)

    contrib.to_csv(PROCESADOS / "contribuciones_anuales.csv")

    print("Promedio por año, en puntos porcentuales (2026: enero a noviembre)")
    print(contrib.groupby(contrib.index.year).mean().round(2))
    print(f"\nResiduo absoluto máximo: {contrib['residuo'].abs().max():.2f}")


if __name__ == "__main__":
    main()
