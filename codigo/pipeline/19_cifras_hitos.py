"""Paso 19 — Cifras de los hitos H2, H3 y H4 que se citan en el texto.

Lee las salidas de los pasos 16 (robustez kt y P10), 17 (economía H3) y 18
(ENSO, zonas y operación por escenario) y escribe en un JSON las medianas,
rangos y estadísticos que usan la tesis, el artículo y las entregas, para
que ninguna cifra del texto se copie a mano.

Salida: resultados/articulo2/19_cifras_hitos.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np
import pandas as pd

from _comun import subtitulo, titulo
from intermitencia import Config

METAS = (0.05, 0.02, 0.01)


def q(s: pd.Series) -> dict:
    s = s.dropna()
    return {"mediana": float(s.median()), "p25": float(s.quantile(0.25)), "p75": float(s.quantile(0.75)),
            "min": float(s.min()), "max": float(s.max())}


def main() -> None:
    cfg = Config.cargar()
    sal = cfg.rutas.salida / "articulo2"
    c: dict = {}
    titulo("paso 19: cifras de los hitos H2, H3 y H4")

    # ---------------- paso 16: kt y P10 ----------------
    x = pd.ExcelFile(sal / "16_robustez_kt_p10.xlsx")
    s16, m16 = x.parse("sitios"), x.parse("modelos").set_index("modelo")
    c["kt"] = {
        "corr_B_Bkt": float(np.corrcoef(s16.B, s16.B_kt)[0, 1]),
        "corr_M_Mkt": float(np.corrcoef(s16.M, s16.M_kt)[0, 1]),
        "modelos": {m: {k: float(m16.loc[m, k]) for k in ("r2_loo", "rmse_loo", "aic", "delta_r2_loo", "p_F")
                        if pd.notna(m16.loc[m, k])} for m in m16.index},
    }

    # ---------------- paso 17: economía ----------------
    x = pd.ExcelFile(sal / "17_economia_h3.xlsx")
    t08, dur, vd = x.parse("T08_costos"), x.parse("T09_duracion"), x.parse("T09_vida_degradacion")
    vt, t10, t11 = x.parse("T09_vertimiento"), x.parse("T10_ley_estirada"), x.parse("T11_sensibilidad")
    eco = {}
    for sis in ("planta_comun", "minimo_costo"):
        for m in METAS:
            g = t08[(t08.sistema == sis) & np.isclose(t08.meta_lpsp, m)]
            eco[f"{sis}_{int(m*100)}"] = {k: float(g[k].median()) for k in
                                          ("p_pv_xD", "e_bess_h", "frac_vertida", "lcoe_pv_usd_mwh",
                                           "lcoe_bess_usd_mwh", "costo_ens_usd_mwh", "costo_total_usd_mwh")}
    c["t08"] = eco
    ok = dur[dur.alcanzable == True].copy()
    base = ok[ok.duracion_h == 4].set_index(["Serie", "meta_lpsp"]).costo_anual_musd
    ok["rel"] = [r.costo_anual_musd / base[(r.Serie, r.meta_lpsp)] - 1 for r in ok.itertuples()]
    c["t09_duracion"] = {f"{int(m*100)}_{int(h)}h": float(ok[np.isclose(ok.meta_lpsp, m) & (ok.duracion_h == h)].rel.median())
                         for m in METAS for h in sorted(ok.duracion_h.unique())}
    c["t09_vida"] = {f"{int(m*100)}": {"ciclos": q(g.ciclos_por_anio), "vida_ciclos_anios": q(g.vida_ciclos_anios),
                                       "lpsp_fin_vida": q(g.lpsp_fin_vida), "lpsp_media_vida": q(g.lpsp_media_vida)}
                     for m, g in vd.groupby("meta_lpsp")}
    c["t09_vertimiento"] = {f"{int(m*100)}_{int(p)}": {"p_pv_xD": float(g.p_pv_xD.median()),
                                                         "costo_neto": float(g.costo_neto_usd_mwh.median()),
                                                         "frac_vertida": float(g.frac_vertida.median())}
                            for (p, m), g in vt.groupby(["precio_vertimiento", "meta_lpsp"])}
    c["t10"] = {k: q(t10[k]) for k in ("kappa_h", "se_rel_kappa", "r2_ley", "beta_estirada", "delta_aic_estirada")}
    c["t11"] = {f"{cs}|{int(m*100)}": float(g.cambio_costo_total_usd_mwh.median())
                for (cs, m), g in t11[t11.caso != "base"].groupby(["caso", "meta_lpsp"])}

    # ---------------- paso 18: ENSO, zonas, operación ----------------
    x = pd.ExcelFile(sal / "18_enso_h4.xlsx")
    an, fases, peor = x.parse("T13_anual"), x.parse("T13_fases").set_index("variable"), x.parse("T13_peor_anio")
    op, cota, zz = x.parse("T15_reglas_escenario").set_index("escenario"), x.parse("T15_cota_escenario"), x.parse("T14_zonas_rango")
    enso = {"anios": int(an.anio_enso.nunique()),
            "fases_anios": an.drop_duplicates("anio_enso").fase.value_counts().to_dict(),
            "peor_anio_fase": peor.fase.value_counts().to_dict(),
            "peor_anio_lpsp2": q(peor.lpsp_R1_2)}
    for f, g in an.groupby("fase"):
        enso[f] = {"anom_PSH": float(g.anom_PSH.median()), "anom_B": float(g.anom_B.median()),
                   "anom_deficit_dias": float(g.anom_deficit_dias.median()),
                   "lpsp2_mediana": float(g.lpsp_R1_2.median()), "lpsp2_p90": float(g.lpsp_R1_2.quantile(0.9)),
                   "frac_sitio_anios_sobre_2": float((g.lpsp_R1_2 > 0.02).mean()),
                   "frac_sitio_anios_sobre_5_meta5": float((g.lpsp_R1_5 > 0.05).mean())}
    enso["kruskal"] = {v: {k: float(fases.loc[v, k]) for k in fases.columns if k != "variable" and pd.notna(fases.loc[v, k])}
                       for v in fases.index}
    c["enso"] = enso
    c["t15"] = {e: {k: float(op.loc[e, k]) for k in op.columns} for e in op.index}
    c["t15_cota_brecha_max_mwh"] = float(cota.brecha_max_mwh.max())
    zr = zz[zz.Zona != "rango 51 sitios"]
    c["t14"] = {"zonas_marcadas": int(zr.marcada.astype(bool).sum()), "leverage_max": float(zr.leverage_modelo.max()),
                "leverage_limite": float(zr.leverage_limite.iloc[0])}

    subtitulo("Resumen")
    for k in ("enso", "t14"):
        print(k, json.dumps(c[k], ensure_ascii=False, default=float)[:900])
    (sal / "19_cifras_hitos.json").write_text(json.dumps(c, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(f"\nEscrito {sal / '19_cifras_hitos.json'}")


if __name__ == "__main__":
    main()
