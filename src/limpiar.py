"""Convierte el JSON original en una tabla mensual validada."""
import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ENTRADA = RAIZ / "data" / "raw" / "inpc_banxico.json"
SALIDA = RAIZ / "data" / "processed" / "inpc_mensual.csv"

NOMBRES = {
    "SP1": "general",
    "SP74625": "subyacente",
    "SP74626": "mercancias",
    "SP74628": "servicios",
    "SP74630": "no_subyacente",
    "SP56337": "agropecuarios",
    "SP74631": "energeticos_tarifas",
}


def main():
    crudo = json.loads(ENTRADA.read_text(encoding="utf-8"))

    columnas = {}
    for serie in crudo["bmx"]["series"]:
        tabla = pd.DataFrame(serie["datos"])
        fechas = pd.to_datetime(tabla["fecha"], format="%d/%m/%Y")
        valores = pd.to_numeric(tabla["dato"].str.replace(",", ""), errors="coerce")
        columnas[NOMBRES[serie["idSerie"]]] = pd.Series(valores.values, index=fechas)

    df = pd.DataFrame(columnas)[list(NOMBRES.values())].sort_index()
    df.index.name = "fecha"

    # Validaciones: si algo falla, el script se detiene
    esperado = pd.date_range("2017-01-01", "2026-11-01", freq="MS")
    assert df.index.equals(esperado), "Faltan meses o hay fechas repetidas"
    assert df.notna().all().all(), "Hay valores faltantes o no numéricos"
    assert (df > 0).all().all(), "Un índice de precios debe ser positivo"

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SALIDA)
    print(f"{df.shape[0]} meses y {df.shape[1]} series guardados en {SALIDA.name}")
    print(df.tail(3).round(2).T)


if __name__ == "__main__":
    main()
