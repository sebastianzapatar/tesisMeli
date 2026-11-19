"""Paso 18 — Resultados complementarios del hito H4 (tareas T13, T14 y T15).

T13  Intermitencia y ENSO. Cada año ENSO (julio a junio, 1998-99 a 2023-24)
     se clasifica como El Niño, neutral o La Niña con el índice RONI de la
     NOAA (datos/enso/roni_ersstv6.csv). Para cada sitio y año se calculan
     la PSH, B y M de los eventos diarios del año (umbral del registro
     completo, para que la definición de evento sea la misma en todos los
     años) y la LPSP de la batería dimensionada para el registro completo.
     Las fases se comparan con Kruskal-Wallis y el tamaño de efecto
     épsilon² = (H − k + 1)/(n − k), sitio por sitio y con las anomalías de
     todos los sitios juntas.
T14  Zonas nuevas fuera del rango de entrenamiento: cada zona se marca si
     su PSH, B o M sale del rango de los 51 sitios o si su palanca
     (leverage) en el modelo adoptado, PSH + B + M, supera 2p/n.
T15  Estrategias de operación por escenario: despacho directo (R1),
     reserva mínima de SOC (R2) y cota de previsión perfecta (programación
     lineal), comparadas por fase ENSO y por tercil de B.

Salida: resultados/articulo2/18_enso_h4.xlsx.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np
import pandas as pd
from scipy import stats

from _comun import cronometro, subtitulo, titulo
from intermitencia import Config, io_datos
from intermitencia.almacenamiento import simular_soc
from intermitencia.eventos import metricas_intermitencia, serie_diaria_deficit
from intermitencia.pv import GHI_STC
from intermitencia.reglas_operacion import simular_regla

FASES = ["El Nino", "Neutral", "La Nina"]
NOMBRE_FASE = {"El Nino": "El Niño", "Neutral": "Neutral", "La Nina": "La Niña"}
MIN_EVENTOS_ANIO = 10


def anio_enso(idx: pd.DatetimeIndex) -> np.ndarray:
    y = idx.year - (idx.month < 7)
    return np.array([f"{a}-{str(a + 1)[-2:]}" for a in y])


def kw(grupos):
    g = [np.asarray(x, float) for x in grupos if len(x) > 0]
    n = sum(len(x) for x in g); k = len(g)
    H, p = stats.kruskal(*g)
    return H, p, max((H - k + 1) / (n - k), 0.0)


def main() -> None:
    cfg = Config.cargar()
    ic = cfg.intermitencia
    ra = cfg.crudo["reglas_articulo2"]
    D = cfg.demanda_mw
    sal = cfg.rutas.salida / "articulo2"
    sitios = pd.read_excel(sal / "10_sitios.xlsx").set_index("Serie")
    comun = pd.read_excel(sal / "10_costo_planta_comun.xlsx")
    p_ref = float(cfg.sustituto["planta_referencia_mw"])
    pr = cfg.planta.performance_ratio
    b = cfg.bess

    roni = pd.read_csv(cfg.rutas.series_51.parents[1] / "enso" / "roni_ersstv6.csv", comment="#")
    roni["roni_medio"] = roni[["JJA", "JAS", "ASO", "SON", "OND", "NDJ", "DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ"]].mean(axis=1)
    roni = roni.set_index("anio_enso")

    titulo("paso 18: ENSO, zonas nuevas y operación por escenario (hito H4)")
    ghi = io_datos.leer_series_horarias(cfg.rutas.series_51, cfg.rutas.cache)
    idx = ghi.index
    ae = anio_enso(idx)
    completos = [a for a in roni.index if (ae == a).sum() >= 8760]
    horas = idx.hour.to_numpy()
    kw_m = dict(umbral=0.0, base="deficit", min_eventos=MIN_EVENTOS_ANIO,
                corregir_tamano_finito=ic.corregir_tamano_finito, metodo_memory=ic.metodo_memory)
    comunes_r = dict(demanda_mw=D, eficiencia_carga=b.eff_carga, eficiencia_descarga=b.eff_descarga,
                     soc_min=b.soc_min_frac, soc_max=b.soc_max_frac, soc_inicial=b.soc_inicial_frac,
                     horas_del_dia=horas, soc_res=float(ra["soc_res"]),
                     ventana_horaria=tuple(ra["ventana_horaria"]))

    filas = []
    with cronometro("métricas y LPSP por año ENSO"):
        for s in ghi.columns:
            g = ghi[s]
            bal = pd.Series(g.to_numpy(float) * p_ref * pr / GHI_STC - D, index=idx)
            dd = serie_diaria_deficit(bal)
            x = -(dd - dd.mean())          # negativo = día de evento (igual que eventos_diarios_centrados)
            ae_d = anio_enso(x.index)
            ens = {}
            for meta in (0.05, 0.02, 0.01):
                e = float(comun[(comun.Serie == s) & np.isclose(comun.meta_lpsp, meta)].e_star_sim_mwh.iloc[0])
                ens[("R1", meta)] = simular_soc(bal.to_numpy(), e, b).ens
                ens[("R2", meta)] = simular_regla(bal.to_numpy(), e, e / b.duracion_h, "R2", **comunes_r).ens_mwh
            for a in completos:
                m = ae == a
                md = ae_d == a
                fila = {"Serie": s, "anio_enso": a, "fase": roni.loc[a, "fase"], "roni_medio": roni.loc[a, "roni_medio"],
                        "PSH": float(g[m].sum() / GHI_STC / (m.sum() / 24))}
                try:
                    mt = metricas_intermitencia(x[md].to_numpy(), **kw_m)
                    fila.update(B=mt["B"], M=mt["M"], n_eventos=mt["n_eventos"])
                except Exception:
                    fila.update(B=np.nan, M=np.nan, n_eventos=0)
                fila["deficit_dias"] = int((x[md] < 0).sum())
                dem = D * m.sum()
                for (regla, meta), v in ens.items():
                    fila[f"lpsp_{regla}_{int(meta * 100)}"] = float(v[m].sum() / dem)
                filas.append(fila)
    an = pd.DataFrame(filas)
    print(f"  {an.anio_enso.nunique()} años ENSO completos; fases: "
          + ", ".join(f"{NOMBRE_FASE[f]} {roni.loc[completos].fase.eq(f).sum()}" for f in FASES))

    # ----- T13: comparación por fase -----
    variables = ["PSH", "B", "M", "deficit_dias", "lpsp_R1_5", "lpsp_R1_2", "lpsp_R1_1"]
    for v in variables:
        an[f"anom_{v}"] = an[v] - an.groupby("Serie")[v].transform("mean")
    res = []
    for v in variables:
        por_sitio = []
        for s, g in an.groupby("Serie"):
            gg = [g[g.fase == f][v].dropna() for f in FASES]
            if min(len(z) for z in gg) >= 3 and g[v].nunique() > 1:
                H, p, e2 = kw(gg)
                por_sitio.append((p, e2))
        ps = np.array(por_sitio)
        Hp, pp, e2p = kw([an[an.fase == f][f"anom_{v}"].dropna() for f in FASES])
        med = {NOMBRE_FASE[f]: an[an.fase == f].groupby("Serie")[v].mean().median() for f in FASES}
        rho, prho = stats.spearmanr(an.roni_medio, an[f"anom_{v}"], nan_policy="omit")
        res.append({"variable": v, **{f"mediana_{k}": val for k, val in med.items()},
                    "sitios_p<0.05": int((ps[:, 0] < 0.05).sum()), "sitios_evaluados": len(ps),
                    "epsilon2_mediana_sitios": float(np.median(ps[:, 1])),
                    "H_anomalias": Hp, "p_anomalias": pp, "epsilon2_anomalias": e2p,
                    "rho_roni_anomalias": rho, "p_rho": prho})
    res = pd.DataFrame(res)
    subtitulo("T13 — fases ENSO (mediana de las medias por sitio; Kruskal-Wallis)")
    print(res.round(4).to_string(index=False))

    # LPSP por fase agregada (ENS de los años de la fase / demanda de esos años)
    lp = an.groupby(["Serie", "fase"])[[c for c in an.columns if c.startswith("lpsp_")]].mean().reset_index()
    peor = an.loc[an.groupby("Serie").lpsp_R1_2.idxmax()][["Serie", "anio_enso", "fase", "lpsp_R1_2"]]
    subtitulo("Peor año (LPSP con la batería de 2 %): conteo de fases")
    print(peor.fase.value_counts().to_string())

    # ----- T15: operación por escenario -----
    terc = pd.qcut(sitios.B, 3, labels=["B baja", "B media", "B alta"])
    lp["tercil_B"] = lp.Serie.map(terc)
    op = []
    for meta in (5, 2, 1):
        lp[f"razon_R2_{meta}"] = lp[f"lpsp_R2_{meta}"] / lp[f"lpsp_R1_{meta}"].replace(0, np.nan)
    for clave, g in list(lp.groupby("fase")) + list(lp.groupby("tercil_B", observed=True)):
        fila = {"escenario": NOMBRE_FASE.get(clave, clave)}
        for meta in (5, 2, 1):
            fila[f"lpsp_R1_{meta}"] = g[f"lpsp_R1_{meta}"].median()
            fila[f"lpsp_R2_{meta}"] = g[f"lpsp_R2_{meta}"].median()
            fila[f"razon_R2_{meta}"] = g[f"razon_R2_{meta}"].median()
        op.append(fila)
    op = pd.DataFrame(op)
    cota = pd.read_excel(sal / "12_cota_lp.xlsx")
    cota["fase"] = [roni.loc[anio_enso(pd.DatetimeIndex([idx[min(int(i) + 720, len(idx) - 1)]]))[0], "fase"]
                    if anio_enso(pd.DatetimeIndex([idx[min(int(i) + 720, len(idx) - 1)]]))[0] in roni.index else "fuera"
                    for i in cota.inicio_h]
    cota["tercil_B"] = cota.Serie.map(terc)
    cl = []
    for clave, g in list(cota.groupby("fase")) + list(cota.groupby("tercil_B", observed=True)):
        cl.append({"escenario": NOMBRE_FASE.get(clave, clave), "ventanas": len(g),
                   "ens_R1_h": g.ens_R1_mwh.sum() / D, "brecha_max_mwh": g.brecha_mwh.abs().max()})
    cl = pd.DataFrame(cl)
    subtitulo("T15 — R1 frente a R2 por escenario (mediana de los sitios)")
    print(op.round(4).to_string(index=False))
    print(cl.to_string(index=False))

    # ----- T14: zonas fuera del rango -----
    z = pd.read_excel(sal / "15_zonas.xlsx")
    Xs = np.column_stack([np.ones(len(sitios)), sitios.PSH, sitios.B, sitios.M])   # modelo adoptado
    XtX = np.linalg.inv(Xs.T @ Xs)
    lim = 2 * Xs.shape[1] / len(sitios)
    filas_z = []
    for _, r in z.iterrows():
        x0 = np.array([1.0, r.PSH, r.B, r.M])
        h = float(x0 @ XtX @ x0)
        fuera = [v for v in ("PSH", "B", "M") if not (sitios[v].min() <= r[v] <= sitios[v].max())]
        filas_z.append({"Zona": r.Zona, "PSH": r.PSH, "B": r.B, "M": r.M, "leverage_modelo": h,
                        "leverage_limite": lim, "fuera_de_rango": ", ".join(fuera) if fuera else "",
                        "marcada": bool(fuera) or h > lim,
                        "error_ln_PSH": r.error_ln_PSH, "error_ln_PSH_B": r["error_ln_PSH+B"],
                        "error_ln_PSH_B_M": r["error_ln_PSH+B+M"]})
    zz = pd.DataFrame(filas_z)
    zz.loc[len(zz)] = {"Zona": "rango 51 sitios", "PSH": f"{sitios.PSH.min():.2f}–{sitios.PSH.max():.2f}",
                       "B": f"{sitios.B.min():.3f}–{sitios.B.max():.3f}", "M": f"{sitios.M.min():.3f}–{sitios.M.max():.3f}"}
    subtitulo("T14 — zonas nuevas frente al rango de entrenamiento")
    print(zz.to_string(index=False))

    with pd.ExcelWriter(sal / "18_enso_h4.xlsx") as xw:
        an.to_excel(xw, sheet_name="T13_anual", index=False)
        res.to_excel(xw, sheet_name="T13_fases", index=False)
        lp.to_excel(xw, sheet_name="T13_lpsp_fase_sitio", index=False)
        peor.to_excel(xw, sheet_name="T13_peor_anio", index=False)
        op.to_excel(xw, sheet_name="T15_reglas_escenario", index=False)
        cl.to_excel(xw, sheet_name="T15_cota_escenario", index=False)
        zz.to_excel(xw, sheet_name="T14_zonas_rango", index=False)
    print(f"\nEscrito {sal / '18_enso_h4.xlsx'}")


if __name__ == "__main__":
    main()
