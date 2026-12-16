"""Escenarios de compra y venta con la red en sitios SINTÉTICOS.

Corre el mismo análisis del paso 21 (intermitencia.escenarios_red.analizar)
sin los Excel de las 51 series: 12 sitios sintéticos, los cuatro patrones de
agrupamiento de los días nublados de las figuras del capítulo 3 (regular,
independiente, agrupado, muy agrupado) con tres niveles de PSH (≈4,2, 5,0 y
5,8 h/día, el rango de los 51 sitios). Sirve para ver el comportamiento de los
escenarios antes de correr el paso 21; **no son resultados de las 51 series**.

Uso (desde codigo/):
    PYTHONPATH=src ./.venv/bin/python experimentos/escenarios_red_sintetico.py
Salida: resultados/experimentos/21_escenarios_red_sintetico.xlsx
"""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "figuras"))

import pandas as pd

from intermitencia import Config
from intermitencia.escenarios_red import analizar, simular_rejilla
from sitios_ilustrativos import SITIOS, ghi_sintetica, psh

ANIOS = 10
ESCALAS_KT = {"PSH baja": 0.85, "PSH media": 1.0, "PSH alta": 1.15}


def main() -> None:
    cfg = Config.cargar()
    er = cfg.crudo["escenarios_red"]
    D = cfg.demanda_mw
    potencias = [float(x) * D for x in er["potencias_pv_xD"]]
    capacidades = [float(x) * D for x in er["capacidades_bess_h"]]
    metas = tuple(float(x) for x in er["metas_lpsp"])

    partes, sitios = [], []
    for nivel, k in ESCALAS_KT.items():
        for i, s in enumerate(SITIOS):
            s2 = replace(s, kt_despejado=s.kt_despejado * k, kt_nublado=s.kt_nublado * k)
            ghi = ghi_sintetica(s2, anios=ANIOS, semilla=42 + i)
            nombre = f"{s.nombre}, {nivel}"
            r = simular_rejilla(ghi, potencias, capacidades, cfg.bess, D, cfg.planta.performance_ratio, metas)
            r.insert(0, "Serie", nombre)
            partes.append(r)
            sitios.append({"Serie": nombre, "agrupamiento": s.nombre, "nivel": nivel, "PSH": psh(ghi)})
    rejilla = pd.concat(partes, ignore_index=True)

    tablas = {"sitios": pd.DataFrame(sitios), **analizar(rejilla, cfg.economia, er, D, cfg.bess.duracion_h)}
    sal = cfg.rutas.salida / "experimentos"
    sal.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(sal / "21_escenarios_red_sintetico.xlsx") as x:
        for nombre, t in tablas.items():
            t.to_excel(x, sheet_name=nombre[:31], index=False)

    pd.set_option("display.width", 220)
    print("SITIOS SINTÉTICOS (no son las 51 series)")
    print(tablas["sitios"].round(2).to_string(index=False))
    print("\nPrecios (USD/MWh)")
    print(tablas["precios"].round(1).to_string(index=False))
    print("\nMejor opción por mercado: medianas y número de sitios por configuración")
    print(tablas["resumen_mercados"].round(3).to_string(index=False))
    s = tablas["sensibilidad"]
    print("\nSensibilidad (mercado base, sin meta): costo mediano y configuración")
    print(s[s.restriccion == "libre"].round(3).to_string(index=False))
    print("\nMapa de decisión (sin meta): ahorro mediano frente a solo red")
    print(tablas["mapa_decision"].pivot(index="compra_cop_kwh", columns="venta_cop_kwh",
                                        values="ahorro_vs_red").round(3).to_string())
    print("\nCAPEX de la batería con el que entra al óptimo libre")
    print(tablas["umbral_capex_bess"].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
