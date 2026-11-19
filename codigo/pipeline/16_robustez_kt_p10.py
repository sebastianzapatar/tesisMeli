"""Paso 16 — Pruebas de robustez del hito H2 (tareas T04 y T06).

1. B y M con eventos definidos sobre el índice de claridad diario kt
   (día de evento = kt por debajo de su media), en lugar del balance
   diario de la planta común. Mide si el agrupamiento depende de cómo se
   define el evento.
2. Un indicador sencillo más contra el que se compara B: el P10 de la
   energía diaria relativo a la media (qué tan malos son los días malos).
3. Comparación LOO de ln(kappa) con estos predictores sobre la misma
   muestra que el paso 11.

Lee resultados/articulo2/10_sitios.xlsx y las series horarias; escribe
resultados/articulo2/16_robustez_kt_p10.xlsx (hojas «sitios» y «modelos»).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np
import pandas as pd

from _comun import titulo
from intermitencia import Config, io_datos
from intermitencia.eventos import indice_claridad_diario, metricas_intermitencia
from intermitencia.sustituto import comparar_modelos


def main() -> None:
    cfg = Config.cargar()
    ic = cfg.intermitencia
    kw = dict(umbral=0.0, base="deficit", min_eventos=ic.min_eventos,
              corregir_tamano_finito=ic.corregir_tamano_finito, metodo_memory=ic.metodo_memory)
    salida = cfg.rutas.salida / "articulo2"
    sitios = pd.read_excel(salida / "10_sitios.xlsx")

    titulo("robustez de B y M: eventos sobre kt y P10 diario")
    ghi = io_datos.leer_series_horarias(cfg.rutas.series_51, cfg.rutas.cache)
    filas = []
    for s in ghi.columns:
        g = ghi[s]
        kt = indice_claridad_diario(g).dropna()
        x = (kt - kt.mean()).to_numpy(float)          # negativo = día de evento
        m = metricas_intermitencia(x, **kw)
        e = g.resample("D").sum()[g.resample("D").count().eq(24)]
        filas.append({"Serie": s, "B_kt": m["B"], "M_kt": m["M"], "n_eventos_kt": m["n_eventos"],
                      "p10_rel_energia_diaria": float(np.percentile(e, 10) / e.mean())})
    rob = pd.DataFrame(filas)
    d = sitios.merge(rob, on="Serie")

    espec = {
        "PSH": ["PSH"],
        "PSH+B": ["PSH", "B"],
        "PSH+B_kt": ["PSH", "B_kt"],
        "PSH+B_kt+M_kt": ["PSH", "B_kt", "M_kt"],
        "PSH+P10": ["PSH", "p10_rel_energia_diaria"],
        "PSH+B+P10": ["PSH", "B", "p10_rel_energia_diaria"],
    }
    comp = comparar_modelos(d, espec, objetivo="kappa_mwh")
    print(comp[["modelo", "r2", "r2_loo", "rmse_loo", "anidado_en", "delta_r2_loo",
                "F_parcial", "p_F"]].round(4).to_string(index=False))
    print(f"\nCorrelación B diaria (balance) vs B_kt: {np.corrcoef(d.B, d.B_kt)[0, 1]:.2f}")
    print(f"Correlación M diaria (balance) vs M_kt: {np.corrcoef(d.M, d.M_kt)[0, 1]:.2f}")

    with pd.ExcelWriter(salida / "16_robustez_kt_p10.xlsx") as xw:
        d[["Serie", "PSH", "B", "M", "B_kt", "M_kt", "n_eventos_kt",
           "p10_rel_energia_diaria"]].to_excel(xw, sheet_name="sitios", index=False)
        comp.to_excel(xw, sheet_name="modelos", index=False)


if __name__ == "__main__":
    main()
