"""Calcula la inflación mensual, acumulada en el año y anual."""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
PROCESADOS = RAIZ / "data" / "processed"


def main():
    df = pd.read_csv(PROCESADOS / "inpc_mensual.csv", index_col="fecha", parse_dates=True)

    mensual = (df / df.shift(1) - 1) * 100
    anual = (df / df.shift(12) - 1) * 100

    # Base YTD: el índice de diciembre del año anterior
    diciembres = df[df.index.month == 12]
    diciembres.index = diciembres.index.year + 1
    base = diciembres.reindex(df.index.year)
    base.index = df.index
    acumulada = (df / base - 1) * 100

    mensual.to_csv(PROCESADOS / "inflacion_mensual.csv")
    acumulada.to_csv(PROCESADOS / "inflacion_acumulada.csv")
    anual.to_csv(PROCESADOS / "inflacion_anual.csv")

    resumen = pd.DataFrame({
        "mensual": mensual.iloc[-1],
        "acumulada": acumulada.iloc[-1],
        "anual": anual.iloc[-1],
    })
    print(f"Último dato: {df.index[-1]:%m/%Y}")
    print(resumen.round(2))


if __name__ == "__main__":
    main()
