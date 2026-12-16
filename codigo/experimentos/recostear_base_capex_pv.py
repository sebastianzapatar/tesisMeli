"""Efecto de los cambios de costos del 16-dic-2026 sin volver a simular.

Escenarios: (1) "ac + VoLL", como estaba hasta el 15-dic-2026; (2) "dc + VoLL",
solo el CAPEX FV en kW DC; (3) "dc + red", vigente: CAPEX FV en kW DC y la ENS
valorada a la tarifa de la red. También se reporta la LPSP en la que el costo
marginal de la batería iguala el valor de la ENS (paso 10).

La frontera planta–batería del paso 10 (la batería mínima que cumple cada
meta con cada planta) no depende de los costos. Por eso se puede volver a
costear con `economia.base_potencia_pv` en "ac" (versión hasta el 15-dic-2026)
y en "dc" (vigente) y comparar el sistema de mínimo costo y el costo a planta
común, sin los Excel crudos. El costeo es el mismo de los pasos 10 y 17.

Es una estimación previa: las cifras definitivas salen de volver a correr
`./run_todo.sh rapido` con los datos, porque las tablas del paso 17 (duración,
degradación) sí simulan con la planta de mínimo costo de cada sitio.

Uso (desde codigo/):
    PYTHONPATH=src ./.venv/bin/python experimentos/recostear_base_capex_pv.py
"""

from dataclasses import replace

import numpy as np
import pandas as pd

from intermitencia import Config
from intermitencia.economia import HORAS_ANIO, costear, lpsp_optima_por_voll

cfg = Config.cargar()
D = cfg.demanda_mw
DURACION = cfg.bess.duracion_h
P_COMUN = float(cfg.sustituto["planta_referencia_mw"])
sal = cfg.rutas.salida / "articulo2"
sitios = pd.read_excel(sal / "10_sitios.xlsx").set_index("Serie")
psh = sitios["PSH_desde_serie"]
frontera = pd.read_csv(sal / "10_sustitucion_planta_bateria.csv.gz")
frontera = frontera[frontera.alcanzable]


def costo(x, serie, eco):
    """Costo anual de un punto de la frontera (igual que costeo_fila del paso 17)."""
    vert = x.frac_vertida * x.p_pv_mw * cfg.planta.performance_ratio * psh[serie] * 365.0
    return costear(x.p_pv_mw, x.e_bess_mwh, x.e_bess_mwh / DURACION, x.lpsp * D * HORAS_ANIO,
                   0.0, vert, D * HORAS_ANIO, eco)


ESCENARIOS = {
    "1 ac + VoLL": replace(cfg.economia, base_potencia_pv="ac", valor_ens="voll"),
    "2 dc + VoLL": replace(cfg.economia, base_potencia_pv="dc", valor_ens="voll"),
    "3 dc + red": replace(cfg.economia, base_potencia_pv="dc", valor_ens="red"),
}

filas = []
for base, eco in ESCENARIOS.items():
    for (serie, meta), g in frontera.groupby(["Serie", "meta_lpsp"]):
        servida = D * HORAS_ANIO * (1 - meta)
        costos = [costo(x, serie, eco) for x in g.itertuples()]
        i = int(np.argmin([c.anual_total_usd for c in costos]))
        x, c = g.iloc[i], costos[i]
        filas.append({"base": base, "sistema": "mínimo costo", "meta_lpsp": meta,
                      "planta_xD": x.p_pv_mw / D, "bateria_h": x.e_bess_mwh / D,
                      "costo_total_usd_mwh": c.anual_total_usd / servida})
        comun = g[np.isclose(g.p_pv_mw, P_COMUN)]
        if len(comun):
            x = comun.iloc[0]
            c = costo(x, serie, eco)
            filas.append({"base": base, "sistema": "planta común", "meta_lpsp": meta,
                          "planta_xD": P_COMUN / D, "bateria_h": x.e_bess_mwh / D,
                          "costo_total_usd_mwh": c.anual_total_usd / servida})

tabla = (pd.DataFrame(filas)
         .groupby(["sistema", "meta_lpsp", "base"])[["planta_xD", "bateria_h", "costo_total_usd_mwh"]]
         .median().round(1))
print("Mediana de los 51 sitios")
print(tabla.to_string())
print("\nValor de la ENS y LPSP económicamente óptima (mediana y rango de los 51 sitios)")
for base, eco in ESCENARIOS.items():
    lo = lpsp_optima_por_voll(sitios.kappa_mwh, eco, DURACION, D)
    print(f"  {base}: {eco.costo_ens_usd_mwh:.1f} USD/MWh -> LPSP óptima "
          f"{np.median(lo):.1%} ({lo.min():.1%} a {lo.max():.1%})")
