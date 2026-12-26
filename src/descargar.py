"""Descarga las series del INPC desde el SIE de Banxico y guarda la respuesta original."""
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "data" / "raw" / "inpc_banxico.json"

SERIES = {
    "SP1": "general",
    "SP74625": "subyacente",
    "SP74626": "mercancias",
    "SP74628": "servicios",
    "SP74630": "no_subyacente",
    "SP56337": "agropecuarios",
    "SP74631": "energeticos_tarifas",
}

# 2017 se necesita para calcular la inflación anual de 2018
INICIO = "2017-01-01"
FIN = "2026-11-30"  # fecha fija para que el resultado sea reproducible


def main():
    load_dotenv(RAIZ / ".env")
    token = os.getenv("BANXICO_TOKEN")
    if not token:
        raise SystemExit("Falta BANXICO_TOKEN en el archivo .env")

    ids = ",".join(SERIES)
    url = f"https://www.banxico.org.mx/SieAPIRest/service/v1/series/{ids}/datos/{INICIO}/{FIN}"
    respuesta = requests.get(url, headers={"Bmx-Token": token}, timeout=30)
    respuesta.raise_for_status()
    datos = respuesta.json()

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")

    for serie in datos["bmx"]["series"]:
        obs = serie.get("datos", [])
        print(f"\n{serie['idSerie']} ({SERIES[serie['idSerie']]})")
        print(f"  Título: {serie['titulo']}")
        if obs:
            print(f"  {len(obs)} datos: {obs[0]['fecha']} a {obs[-1]['fecha']}")
        else:
            print("  SIN DATOS")


if __name__ == "__main__":
    main()
