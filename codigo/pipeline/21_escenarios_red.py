"""Paso 21 — Escenarios de compra y venta con la red.

Con el sistema conectado, ¿qué conviene en cada sitio: solo red, planta FV
con red o planta FV con batería y red? Se simula una rejilla de planta y
batería (config.yaml, sección escenarios_red) y se costea con cada mercado:

* aislado (la ENS vale el VoLL y no se vende nada), como referencia;
* red sin venta, venta a bolsa, venta a precio de subasta y medición neta.

Para cada mercado se busca la mejor opción libre y con las metas de
firmeza (LPSP de 5, 2 y 1 %). Sobre el mercado base se hace la sensibilidad
de un parámetro a la vez (compra, venta, CAPEX FV, CAPEX batería, tasa de
descuento, de 0,5 a 1,5 veces), el mapa de decisión compra × venta y el
CAPEX de la batería con el que esta entra al óptimo.

La rejilla simulada se guarda en 21_rejilla.csv.gz: con ella las figuras y
cualquier sensibilidad nueva se recalculan sin volver a simular.

Salidas en resultados/articulo2/21_*.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd

from _comun import cronometro, titulo
from intermitencia import Config, io_datos
from intermitencia.escenarios_red import analizar, simular_rejilla


def main() -> None:
    cfg = Config.cargar()
    er = cfg.crudo["escenarios_red"]
    D = cfg.demanda_mw
    sal = cfg.rutas.salida / "articulo2"
    sal.mkdir(parents=True, exist_ok=True)
    titulo("paso 21: escenarios de compra y venta con la red")

    ghi = io_datos.leer_series_horarias(cfg.rutas.series_51, cfg.rutas.cache)
    potencias = [float(x) * D for x in er["potencias_pv_xD"]]
    capacidades = [float(x) * D for x in er["capacidades_bess_h"]]
    metas = tuple(float(x) for x in er["metas_lpsp"])

    partes = []
    with cronometro(f"rejilla de {len(potencias)} plantas x {len(capacidades)} baterías en {ghi.shape[1]} sitios"):
        for serie in ghi.columns:
            r = simular_rejilla(ghi[serie].to_numpy(float), potencias, capacidades, cfg.bess, D,
                                cfg.planta.performance_ratio, metas)
            r.insert(0, "Serie", serie)
            partes.append(r)
    rejilla = pd.concat(partes, ignore_index=True)
    rejilla.to_csv(sal / "21_rejilla.csv.gz", index=False)

    tablas = analizar(rejilla, cfg.economia, er, D, cfg.bess.duracion_h)
    with pd.ExcelWriter(sal / "21_escenarios_red.xlsx") as x:
        for nombre, t in tablas.items():
            t.to_excel(x, sheet_name=nombre[:31], index=False)

    pd.set_option("display.width", 200)
    print("\nPrecios (USD/MWh)")
    print(tablas["precios"].to_string(index=False))
    print("\nMejor opción por mercado (mediana de los sitios y número de sitios por configuración)")
    print(tablas["resumen_mercados"].round(3).to_string(index=False))
    print("\nCAPEX de la batería con el que entra al óptimo libre (mercado base)")
    print(tablas["umbral_capex_bess"].round(3).to_string(index=False))
    print(f"\nGuardado en {sal}/21_escenarios_red.xlsx y 21_rejilla.csv.gz")


if __name__ == "__main__":
    main()
