"""Paso 17 — Economía y dimensionamiento del hito H3 (tareas T08 a T11).

Lee las salidas del paso 10 y vuelve a simular solo donde hace falta.

T08  Costos separados: LCOE técnico de la planta y de la batería, costo de
     la energía no suministrada (ENS) y costo total, todos por MWh servido,
     para la planta común (7,5D) y para el sistema de mínimo costo.
T09  Batería con potencia propia y vida útil:
     a) la potencia de la batería como tercera variable: con la planta de
        mínimo costo fija, se busca por bisección la capacidad que cumple
        cada meta con duraciones E/P de 4, 8, 12, 16 y 20 h y se costea;
     b) vida útil = mínimo entre la vida calendario y la vida por ciclos
        (ciclos de vida / ciclos equivalentes por año simulados);
     c) degradación lineal hasta el 80 % de la capacidad al final de la
        vida: LPSP media en la vida y capacidad necesaria al final de ella;
     d) valor del vertimiento: el excedente vertido se vende a 0, 46 y
        92 USD/MWh y se vuelve a elegir el sistema de mínimo costo.
T10  Ley estirada: resumen de beta, ΔAIC y error estándar de kappa.
T11  Sensibilidad ±30 % del valor de la ENS (precio de la red o VoLL), el CAPEX de la batería, el CAPEX de la
     planta y la tasa de descuento sobre la planta óptima, la batería óptima
     y el costo total (se recostea la frontera planta–batería del paso 10,
     que no depende de los costos).

Salidas en resultados/articulo2/17_*.xlsx.
"""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np
import pandas as pd

from _comun import cronometro, titulo
from intermitencia import Config, io_datos
from intermitencia.confiabilidad import evaluar
from intermitencia.dimensionamiento import capacidad_para_lpsp
from intermitencia.economia import HORAS_ANIO, costear
from intermitencia.pv import GHI_STC



def gen_anual_mwh(p_mw: float, psh: float, pr: float) -> float:
    return p_mw * pr * psh * 365.0


def costeo_fila(p, e, d_h, lpsp, frac_vert, psh, cfg, eco):
    D = cfg.demanda_mw
    ens = lpsp * D * HORAS_ANIO
    vert = frac_vert * gen_anual_mwh(p, psh, cfg.planta.performance_ratio)
    return costear(p, e, e / d_h, ens, 0.0, vert, D * HORAS_ANIO, eco)


def main() -> None:
    cfg = Config.cargar()
    eco = cfg.economia
    D = cfg.demanda_mw
    sal = cfg.rutas.salida / "articulo2"
    sitios = pd.read_excel(sal / "10_sitios.xlsx").set_index("Serie")
    psh = sitios["PSH_desde_serie"]
    minimo = pd.read_excel(sal / "10_minimo_costo.xlsx")
    comun = pd.read_excel(sal / "10_costo_planta_comun.xlsx")
    frontera = pd.read_csv(sal / "10_sustitucion_planta_bateria.csv.gz")
    frontera = frontera[frontera.alcanzable].copy()
    p_ref = float(cfg.sustituto["planta_referencia_mw"])
    dur = cfg.bess.duracion_h
    # Supuestos de T09 y T11 (config.yaml, sección economia_h3).
    h3 = cfg.crudo["economia_h3"]
    duraciones_h = [float(d) for d in h3["duraciones_h"]]
    fade_fin_vida = float(h3["capacidad_fin_vida_frac"])
    # Con degradación lineal, a mitad de la vida queda el promedio de los extremos
    # (0,9 con fin de vida al 80 %); Simpson necesita justo ese punto.
    fade_mitad_vida = (1.0 + fade_fin_vida) / 2.0
    precios_vertimiento = [float(x) for x in h3["precios_vertimiento_usd_mwh"]]
    variacion = float(h3["variacion_sensibilidad"])

    titulo("paso 17: economía y dimensionamiento (hito H3)")

    # ---------------- T08: costos separados -------------------------------
    filas = []
    for _, r in minimo.iterrows():
        c = costeo_fila(r.p_pv_mw, r.e_bess_mwh, dur, r.lpsp, r.frac_vertida, psh[r.Serie], cfg, eco)
        filas.append(("minimo_costo", r.Serie, r.objetivo_lpsp, r.p_pv_mw, r.e_bess_mwh, r.frac_vertida, c))
    for _, r in comun.iterrows():
        c = costeo_fila(p_ref, r.e_star_sim_mwh, dur, r.meta_lpsp, r.frac_vertida, psh[r.Serie], cfg, eco)
        filas.append(("planta_comun", r.Serie, r.meta_lpsp, p_ref, r.e_star_sim_mwh, r.frac_vertida, c))
    from intermitencia.economia import crf, _factor_reemplazos
    f = crf(eco.tasa_descuento, eco.vida_proyecto_anios)
    fr = _factor_reemplazos(eco.vida_bess_anios, eco.vida_proyecto_anios, eco.tasa_descuento)
    t08 = []
    for sis, s, meta, p, e, fv, c in filas:
        serv = c.energia_servida_mwh_anio
        anual_pv = eco.capex_pv_usd_kw_modelo * p * 1e3 * f + eco.opex_pv_usd_kw_anio_modelo * p * 1e3
        anual_bess = fr * (eco.capex_bess_energia_usd_kwh * e * 1e3 + eco.capex_bess_potencia_usd_kw * e / dur * 1e3) * f \
            + eco.opex_bess_usd_kwh_anio * e * 1e3
        t08.append({"sistema": sis, "Serie": s, "meta_lpsp": meta, "p_pv_xD": p / D, "e_bess_h": e / D,
                    "frac_vertida": fv,
                    "lcoe_pv_usd_mwh": anual_pv / serv, "lcoe_bess_usd_mwh": anual_bess / serv,
                    "lcoe_tecnico_usd_mwh": (anual_pv + anual_bess) / serv,
                    "costo_ens_usd_mwh": c.anual_ens_usd / serv,
                    "costo_total_usd_mwh": (anual_pv + anual_bess + c.anual_ens_usd) / serv})
    t08 = pd.DataFrame(t08)
    print("\nT08 — costos por MWh servido (mediana de los 51 sitios)")
    print(t08.groupby(["sistema", "meta_lpsp"])[["p_pv_xD", "e_bess_h", "lcoe_pv_usd_mwh", "lcoe_bess_usd_mwh",
                                                 "lcoe_tecnico_usd_mwh", "costo_ens_usd_mwh",
                                                 "costo_total_usd_mwh"]].median().round(1).to_string())

    # ---------------- T09: potencia, vida, degradación, vertimiento -------
    ghi = io_datos.leer_series_horarias(cfg.rutas.series_51, cfg.rutas.cache)
    pot, deg = [], []
    with cronometro("T09: duraciones y degradación"):
        for _, r in minimo.iterrows():
            s, meta, p = r.Serie, float(r.objetivo_lpsp), float(r.p_pv_mw)
            bal = (ghi[s].to_numpy(float) * p * cfg.planta.performance_ratio / GHI_STC - D)
            n_anios = bal.size / HORAS_ANIO
            for d in duraciones_h:
                b = replace(cfg.bess, duracion_h=d)
                e = capacidad_para_lpsp(bal, meta, b, D)
                if not np.isfinite(e):
                    pot.append({"Serie": s, "meta_lpsp": meta, "duracion_h": d, "alcanzable": False}); continue
                m = evaluar(bal, e, b, D)
                c = costear(p, e, e / d, m.ens_mwh / n_anios, m.descarga_mwh / n_anios,
                            m.vertimiento_mwh / n_anios, D * HORAS_ANIO, eco)
                pot.append({"Serie": s, "meta_lpsp": meta, "duracion_h": d, "alcanzable": True,
                            "p_pv_mw": p, "e_bess_mwh": e, "p_bess_mw": e / d,
                            "costo_anual_musd": c.anual_total_usd / 1e6, "frac_vertida": m.frac_vertida,
                            "ciclos_por_anio": m.ciclos_por_anio})
            # degradación lineal 100 % -> fin de vida en la vida calendario (batería de 4 h)
            e0 = float(r.e_bess_mwh)
            lp = {}
            for k in (1.0, fade_mitad_vida, fade_fin_vida):
                lp[k] = evaluar(bal, e0 * k, cfg.bess, D).lpsp
            e_fin = capacidad_para_lpsp(bal, meta, cfg.bess, D) / fade_fin_vida
            cyc = float(r.ciclos_por_anio)
            vida_ciclos = eco.ciclos_vida / cyc if cyc > 0 else np.inf
            deg.append({"Serie": s, "meta_lpsp": meta, "e_bess_mwh": e0, "ciclos_por_anio": cyc,
                        "vida_ciclos_anios": vida_ciclos,
                        "vida_util_anios": min(eco.vida_bess_anios, vida_ciclos),
                        "lpsp_inicio": lp[1.0], "lpsp_mitad_vida": lp[fade_mitad_vida], "lpsp_fin_vida": lp[fade_fin_vida],
                        "lpsp_media_vida": (lp[1.0] + 4 * lp[fade_mitad_vida] + lp[fade_fin_vida]) / 6,  # Simpson
                        "e_fin_vida_mwh": e_fin, "aumento_e_fin_vida": e_fin / e0 - 1})
    pot = pd.DataFrame(pot); deg = pd.DataFrame(deg)
    ok = pot[pot.alcanzable]
    base = ok[ok.duracion_h == dur].set_index(["Serie", "meta_lpsp"])["costo_anual_musd"]
    ok = ok.assign(cambio_costo=ok.apply(lambda x: x.costo_anual_musd / base[(x.Serie, x.meta_lpsp)] - 1, axis=1))
    mejor = ok.loc[ok.groupby(["Serie", "meta_lpsp"]).costo_anual_musd.idxmin()]
    print("\nT09a — duración E/P (mediana): costo relativo al de 4 h")
    print(ok.groupby(["meta_lpsp", "duracion_h"])[["e_bess_mwh", "p_bess_mw", "cambio_costo", "frac_vertida"]]
          .median().round(3).to_string())
    print("Duración óptima (conteo de sitios):")
    print(mejor.groupby(["meta_lpsp", "duracion_h"]).size().unstack(fill_value=0).to_string())
    print("\nT09b,c — vida y degradación (mediana)")
    print(deg.groupby("meta_lpsp")[["ciclos_por_anio", "vida_ciclos_anios", "vida_util_anios", "lpsp_inicio",
                                    "lpsp_media_vida", "lpsp_fin_vida", "aumento_e_fin_vida"]].median().round(4).to_string())

    vt = []
    for precio in precios_vertimiento:
        e2 = replace(eco, costo_vertimiento_usd_mwh=-precio)
        for (s, meta), g in frontera.groupby(["Serie", "meta_lpsp"]):
            costos = [costeo_fila(x.p_pv_mw, x.e_bess_mwh, dur, x.lpsp, x.frac_vertida, psh[s], cfg, e2).anual_total_usd
                      for x in g.itertuples()]
            i = int(np.argmin(costos)); x = g.iloc[i]
            vt.append({"precio_vertimiento": precio, "Serie": s, "meta_lpsp": meta, "p_pv_xD": x.p_pv_mw / D,
                       "e_bess_h": x.e_bess_mwh / D, "frac_vertida": x.frac_vertida,
                       "costo_neto_usd_mwh": costos[i] / (D * HORAS_ANIO * (1 - meta))})
    vt = pd.DataFrame(vt)
    print("\nT09d — valor del vertimiento (mediana)")
    print(vt.groupby(["meta_lpsp", "precio_vertimiento"])[["p_pv_xD", "e_bess_h", "frac_vertida",
                                                           "costo_neto_usd_mwh"]].median().round(2).to_string())

    # ---------------- T10: ley estirada ---------------------------------
    t10 = sitios[["PSH", "B", "kappa_mwh", "se_kappa_mwh", "r2_ley", "kappa_estirada_mwh",
                  "beta_estirada", "delta_aic_estirada"]].copy()
    t10["kappa_h"] = t10.kappa_mwh / D
    t10["se_rel_kappa"] = t10.se_kappa_mwh / t10.kappa_mwh
    t10["kappa_estirada_h"] = t10.kappa_estirada_mwh / D
    print("\nT10 — ley estirada")
    print(t10[["kappa_h", "se_rel_kappa", "r2_ley", "kappa_estirada_h", "beta_estirada",
               "delta_aic_estirada"]].describe().round(3).to_string())
    print("r(beta, B) =", round(np.corrcoef(t10.beta_estirada, t10.B)[0, 1], 2),
          " r(beta, PSH) =", round(np.corrcoef(t10.beta_estirada, t10.PSH)[0, 1], 2))

    # ---------------- T11: sensibilidad ±30 % ---------------------------
    casos = {"base": eco}
    ens = ("Precio de la red", ["precio_red_cop_kwh"]) if eco.valor_ens == "red" else ("VoLL", ["voll_usd_mwh"])
    for nombre, campo in [ens,
                          ("CAPEX batería", ["capex_bess_energia_usd_kwh", "capex_bess_potencia_usd_kw"]),
                          ("CAPEX FV", ["capex_pv_usd_kw"]),
                          ("Tasa de descuento", ["tasa_descuento"])]:
        pct = f"{variacion * 100:.0f} %"
        for signo, k in ((f"−{pct}", 1 - variacion), (f"+{pct}", 1 + variacion)):
            casos[f"{nombre} {signo}"] = replace(eco, **{c: getattr(eco, c) * k for c in campo})
    t11 = []
    for caso, e2 in casos.items():
        for (s, meta), g in frontera.groupby(["Serie", "meta_lpsp"]):
            costos = [costeo_fila(x.p_pv_mw, x.e_bess_mwh, dur, x.lpsp, x.frac_vertida, psh[s], cfg, e2).anual_total_usd
                      for x in g.itertuples()]
            i = int(np.argmin(costos)); x = g.iloc[i]
            t11.append({"caso": caso, "Serie": s, "meta_lpsp": meta, "p_pv_xD": x.p_pv_mw / D,
                        "e_bess_h": x.e_bess_mwh / D,
                        "costo_total_usd_mwh": costos[i] / (D * HORAS_ANIO * (1 - meta))})
    t11 = pd.DataFrame(t11)
    b = t11[t11.caso == "base"].set_index(["Serie", "meta_lpsp"])
    t11 = t11.join(b[["p_pv_xD", "e_bess_h", "costo_total_usd_mwh"]], on=["Serie", "meta_lpsp"], rsuffix="_base")
    for c in ["p_pv_xD", "e_bess_h", "costo_total_usd_mwh"]:
        t11[f"cambio_{c}"] = t11[c] / t11[f"{c}_base"] - 1
    print("\nT11 — sensibilidad (mediana de los 51 sitios, meta 2 %)")
    print(t11[t11.meta_lpsp == 0.02].groupby("caso", sort=False)[["p_pv_xD", "e_bess_h", "costo_total_usd_mwh",
          "cambio_p_pv_xD", "cambio_e_bess_h", "cambio_costo_total_usd_mwh"]].median().round(3).to_string())

    with pd.ExcelWriter(sal / "17_economia_h3.xlsx") as xw:
        t08.to_excel(xw, sheet_name="T08_costos", index=False)
        pot.to_excel(xw, sheet_name="T09_duracion", index=False)
        deg.to_excel(xw, sheet_name="T09_vida_degradacion", index=False)
        vt.to_excel(xw, sheet_name="T09_vertimiento", index=False)
        t10.reset_index().to_excel(xw, sheet_name="T10_ley_estirada", index=False)
        t11.to_excel(xw, sheet_name="T11_sensibilidad", index=False)
    print(f"\nEscrito {sal / '17_economia_h3.xlsx'}")


if __name__ == "__main__":
    main()
