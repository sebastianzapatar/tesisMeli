"""Paso 20 — Visor interactivo de las 51 subestaciones.

Reúne, para cada subestación, los resultados que ya calculó el pipeline
(pasos 10, 11, 14 y 18) y genera una página HTML autocontenida para
recorrerlas una por una:

- recurso: PSH;
- intermitencia: B, M, número de eventos, tiempo medio entre eventos,
  duración media y racha máxima de días de déficit;
- batería para una misma meta de confiabilidad (LPSP de 5, 2 o 1 %):
  E* simulada por bisección, κ simulada y κ predicha por el modelo
  adoptado ln κ = f(PSH, B, M);
- costo (planta común y sistema de mínimo costo), parte de la batería
  debida al orden de los días y comportamiento por fase ENSO;
- franja diaria de PSH con los días de evento de déficit.

No simula nada nuevo, salvo la franja diaria, que se recalcula con las
mismas funciones del paso 10 (eventos diarios sobre la planta común).

Entradas
    resultados/articulo2/10_sitios.xlsx, 10_costo_planta_comun.xlsx,
    10_minimo_costo.xlsx, 10_resumen.json, 13_cifras.json,
    14_sustitutos_sitios.xlsx (opcional), 18_enso_h4.xlsx (opcional)
    ../datos/coordenadas_subestaciones.csv
    visor/plantilla_visor.html, visor/colombia.json y visor/proyectos_reales.json
Salidas
    resultados/visor/visor_subestaciones.html  (abrir en el navegador)
    resultados/visor/tabla_subestaciones.xlsx   (todos los valores)
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np
import pandas as pd

from _comun import cronometro, titulo
from intermitencia import Config, io_datos
from intermitencia.eventos import detectar_eventos, eventos_diarios_centrados
from intermitencia.pv import GHI_STC

CODIGO = Path(__file__).resolve().parents[1]
MARCA = "/*__DATOS__*/null"


def _excel(ruta: Path, **kw) -> pd.DataFrame | None:
    return pd.read_excel(ruta, **kw) if ruta.exists() else None


def _f(x, nd: int = 4):
    """Número JSON (None si no es finito)."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return round(x, nd) if np.isfinite(x) else None


def leer_coordenadas(ruta: Path, series: list[str]) -> pd.DataFrame:
    c = pd.read_csv(ruta, encoding="utf-8")
    c["Serie"] = c["Serie"].map(io_datos.normalizar_nombre)
    faltan = sorted(set(series) - set(c["Serie"]))
    if faltan:
        print(f"  ! Sin fila en {ruta.name}: {', '.join(faltan)} (se listan sin punto en el mapa)")
    return c.set_index("Serie")


def franja_diaria(ghi: pd.Series, p_ref: float, cfg: Config) -> tuple[str, int, float]:
    """PSH diaria y días de evento de déficit, codificados en base64.

    Cada día calendario es un byte: los 7 bits bajos son round(PSH·20)
    (resolución de 0,05 h/día) y el bit alto marca el día de evento. Los
    eventos se detectan exactamente como en el paso 10, sobre la misma
    serie diaria (que incluye los 29 de febrero sin horas), de modo que el
    visor puede recalcular B y M y obtener los mismos valores.
    Devuelve también el déficit diario medio del sitio [MWh/día], que es el
    umbral de los días de evento.
    """
    ic = cfg.intermitencia
    bal = ghi * p_ref * cfg.planta.performance_ratio / GHI_STC - cfg.demanda_mw
    x = eventos_diarios_centrados(bal)
    ev = detectar_eventos(x, umbral=ic.umbral_mw, base=ic.base_evento)
    activo = np.zeros(x.size, dtype=bool)
    for i, d in zip(ev.inicios, ev.duraciones):
        activo[i:i + d] = True

    psh = ghi.resample("D").sum() / GHI_STC
    if psh.size != x.size:
        raise ValueError("La serie diaria de PSH y la de déficit no tienen el mismo largo.")
    v = np.clip(np.round(psh.to_numpy() * 20), 0, 127).astype(np.uint8)
    v[activo] |= 128
    d_medio = float((-bal.clip(upper=0.0)).resample("D").sum().mean())
    return base64.b64encode(v.tobytes()).decode("ascii"), int(ev.n_eventos), d_medio


def main() -> None:
    cfg = Config.cargar()
    art = cfg.rutas.salida / "articulo2"
    salida = cfg.rutas.salida / "visor"
    salida.mkdir(parents=True, exist_ok=True)
    titulo("visor de las 51 subestaciones")

    resumen = json.loads((art / "10_resumen.json").read_text(encoding="utf-8"))
    p_ref = float(resumen["planta_referencia_mw"])
    metas = [float(m) for m in resumen["metas_lpsp"]]
    dem = cfg.demanda_mw
    cifras = json.loads((art / "13_cifras.json").read_text(encoding="utf-8"))
    coef = cifras["coef_PSH+B+M"]          # ln κ [MWh] = intercepto + ...
    mod = cifras["modelo_PSH+B+M"]

    sitios = pd.read_excel(art / "10_sitios.xlsx")
    sitios["Serie"] = sitios["Serie"].map(io_datos.normalizar_nombre)
    costo = pd.read_excel(art / "10_costo_planta_comun.xlsx")
    minimo = pd.read_excel(art / "10_minimo_costo.xlsx")
    sust = _excel(art / "14_sustitutos_sitios.xlsx")
    enso = _excel(art / "18_enso_h4.xlsx", sheet_name=["T13_anual", "T13_peor_anio"])
    for df in (costo, minimo, sust):
        if df is not None:
            df["Serie"] = df["Serie"].map(io_datos.normalizar_nombre)

    coords = leer_coordenadas(CODIGO.parent / "datos" / "coordenadas_subestaciones.csv",
                              sitios["Serie"].tolist())

    ghi = None
    try:
        with cronometro("lectura de las series horarias"):
            ghi = io_datos.leer_series_horarias(cfg.rutas.series_51, cfg.rutas.cache)
    except (FileNotFoundError, OSError) as e:
        print(f"  ! No se encontraron las series horarias ({e}).")
        print("    El visor se genera sin la franja de días. Para incluirla, copia los")
        print("    Excel de GHI en datos/51 series/ (ver datos/DATOS.md) y vuelve a correr.")

    # κ predicha por el modelo adoptado (en MWh; se pasa a horas de demanda)
    ln_k = (coef["intercepto"] + coef["PSH"] * sitios["PSH"]
            + coef["B"] * sitios["B"] + coef["M"] * sitios["M"])
    sitios["kappa_modelo_mwh"] = np.exp(ln_k)

    # Años ENSO por sitio
    anual = enso["T13_anual"] if enso else None
    if anual is not None:
        anual = anual.copy()
        anual["Serie"] = anual["Serie"].map(io_datos.normalizar_nombre)
        anual["fase"] = anual["fase"].replace({"La Nina": "La Niña", "El Nino": "El Niño"})
    anios_enso = []
    if anual is not None:
        fa = anual.drop_duplicates("anio_enso")[["anio_enso", "fase", "roni_medio"]]
        anios_enso = [{"anio": r.anio_enso, "fase": r.fase, "roni": _f(r.roni_medio, 2)}
                      for r in fa.itertuples()]

    registros, tabla = [], []
    with cronometro("reunir los resultados de los 51 sitios"):
        for r in sitios.itertuples():
            s = r.Serie
            franja, n_ev, d_medio = (None, None, None) if ghi is None else franja_diaria(ghi[s], p_ref, cfg)
            if n_ev is not None and n_ev != int(r.n_eventos_dias):
                print(f"  ! {s}: {n_ev} eventos en la franja frente a {r.n_eventos_dias} del paso 10")

            c = coords.loc[s] if s in coords.index else None
            ubic = None
            if c is not None and pd.notna(c["lat"]):
                ubic = {"lat": float(c["lat"]), "lon": float(c["lon"]),
                        "dep": str(c["departamento"]), "mun": str(c["municipio"]),
                        "precision": str(c["precision"])}

            ln_err = float(np.log(r.kappa_modelo_mwh / r.kappa_mwh))
            reg = {
                "nombre": s, "ubic": ubic,
                "psh": _f(r.PSH, 3), "B": _f(r.B), "M": _f(r.M),
                "n_eventos": int(r.n_eventos_dias), "tau_medio": _f(r.tau_medio_dias, 2),
                "duracion_media": _f(r.duracion_media_dias, 2),
                "racha_max": int(r.racha_max_deficit_dias),
                "B_horaria": _f(r.B_horaria),
                "kappa_h": _f(r.kappa_mwh / dem, 3), "kappa_se_h": _f(r.se_kappa_mwh / dem, 3),
                "kappa_modelo_h": _f(r.kappa_modelo_mwh / dem, 3), "error_ln_modelo": _f(ln_err, 3),
                "L0": _f(r.L0), "r2_ley": _f(r.r2_ley, 3),
                "lpsp_sin_bess": _f(r.lpsp_sin_bess), "vertida_sin_bess": _f(r.frac_vertida_sin_bess),
                "lpsp_voll": _f(r.lpsp_optima_voll), "franja": franja,
                "deficit_medio_mwh": _f(d_medio, 1), "metas": {},
            }
            fila_tab = {"Serie": s, "PSH_h_dia": r.PSH, "B": r.B, "M": r.M,
                        "eventos": r.n_eventos_dias, "tau_medio_dias": r.tau_medio_dias,
                        "duracion_media_dias": r.duracion_media_dias,
                        "racha_max_dias": r.racha_max_deficit_dias,
                        "kappa_h": r.kappa_mwh / dem, "kappa_modelo_h": r.kappa_modelo_mwh / dem}

            for m in metas:
                k = f"{m:.0%}"
                cc = costo[(costo.Serie == s) & np.isclose(costo.meta_lpsp, m)]
                mm = minimo[(minimo.Serie == s) & np.isclose(minimo.objetivo_lpsp, m)]
                e_sim = float(cc.e_star_sim_mwh.iloc[0]) if len(cc) else np.nan
                # E* que daría el modelo sin simular: κ̂·ln(L0/LPSP*), con L0 del sitio
                e_mod = r.kappa_modelo_mwh * np.log(r.L0 / m) if r.L0 > m else np.nan
                d = {
                    "E_h": _f(e_sim / dem, 2), "E_mwh": _f(e_sim, 1),
                    "E_ley_h": _f(cc.e_star_ley_mwh.iloc[0] / dem, 2) if len(cc) else None,
                    "E_modelo_h": _f(e_mod / dem, 2),
                    "lcoe": _f(cc.lcoe_usd_mwh.iloc[0], 1) if len(cc) else None,
                    "costo_bess_musd": _f(cc.costo_bess_musd_anio.iloc[0], 2) if len(cc) else None,
                    "costo_pp_kusd_mw": _f(cc.costo_por_pp_musd_anio.iloc[0] * 1000 / dem, 1) if len(cc) else None,
                    "costo_marginal": _f(cc.costo_marginal_usd_mwh_ens.iloc[0], 0) if len(cc) else None,
                    "vertida": _f(cc.frac_vertida.iloc[0], 3) if len(cc) else None,
                    "ciclos": _f(cc.ciclos_por_anio.iloc[0], 0) if len(cc) else None,
                }
                if len(mm):
                    d["min_planta_D"] = _f(mm.p_pv_mw.iloc[0] / dem, 2)
                    d["min_E_h"] = _f(mm.e_bess_mwh.iloc[0] / dem, 2)
                    d["min_lcoe"] = _f(mm.lcoe_usd_mwh.iloc[0], 1)
                    d["min_vertida"] = _f(mm.frac_vertida.iloc[0], 3)
                if sust is not None:
                    col = f"E_{k}_h"
                    ss = sust[sust.Serie == s]
                    if len(ss) and col in ss:
                        obs = ss[ss.tipo == "real"][col].mean()
                        mes = ss[ss.tipo == "mes"][col].mean()
                        todo = ss[ss.tipo == "todo"][col].mean()
                        d["orden_pct"] = _f(100 * (obs - todo) / obs, 1)
                        d["orden_mes_pct"] = _f(100 * (mes - todo) / obs, 1)
                        d["orden_rachas_pct"] = _f(100 * (obs - mes) / obs, 1)
                        d["E_barajado_h"] = _f(todo, 2)
                if anual is not None:
                    a = anual[anual.Serie == s]
                    col = f"lpsp_R1_{int(round(m * 100))}"
                    if col in a:
                        d["anual"] = [_f(v, 5) for v in a[col]]
                        d["pct_anios_sobre_meta"] = _f(100 * (a[col] > m).mean(), 1)
                        por_fase = a.groupby("fase")[col]
                        d["lpsp_fase"] = {f: _f(v, 5) for f, v in por_fase.median().items()}
                        d["sobre_meta_fase"] = {f: _f(100 * (g > m).mean(), 1) for f, g in por_fase}
                        peor = a.loc[a[col].idxmax()]
                        d["peor_anio"] = {"anio": peor.anio_enso, "fase": peor.fase,
                                          "lpsp": _f(peor[col], 5)}
                reg["metas"][k] = d
                fila_tab.update({f"E_{k}_h": e_sim / dem, f"E_{k}_MWh_20MW": e_sim,
                                 f"E_modelo_{k}_h": e_mod / dem,
                                 f"LCOE_{k}_USD_MWh": d["lcoe"],
                                 f"minimo_costo_planta_{k}_xD": d.get("min_planta_D"),
                                 f"minimo_costo_bateria_{k}_h": d.get("min_E_h"),
                                 f"orden_dias_{k}_pct": d.get("orden_pct"),
                                 f"anios_sobre_meta_{k}_pct": d.get("pct_anios_sobre_meta")})
            registros.append(reg)
            tabla.append(fila_tab)

    datos = {
        "titulo": "Subestaciones: sol, intermitencia y batería",
        "demanda_mw": dem, "planta_mw": p_ref, "planta_D": p_ref / dem,
        "metas": [f"{m:.0%}" for m in metas],
        "modelo": {"intercepto_h": coef["intercepto"] - np.log(dem), "PSH": coef["PSH"],
                   "B": coef["B"], "M": coef["M"], "r2_loo": mod["r2_loo"],
                   "r2_bloques": mod.get("r2_bloques"), "p_M": mod.get("p_F")},
        "c_E_kusd_h_mw": _f(resumen["c_E_usd_mwh_anio"] / 1000, 2),
        "inicio": str(ghi.index[0].date()) if ghi is not None else None,
        "anios_enso": anios_enso,
        "modelos": {k: _f(cifras.get(f"modelo_{k}", {}).get("r2_loo"), 3)
                    for k in ("PSH", "PSH+B", "PSH+M", "PSH+B+M")},
        "pendiente_solo_PSH": _f(np.polyfit(sitios["PSH"], np.log(sitios["kappa_mwh"]), 1)[0], 3),
        "B_dias_al_azar": _f(sust[sust.tipo == "todo"]["B"].median(), 3) if sust is not None else None,
        "sitios": registros,
    }
    ruta_mundo = CODIGO / "visor" / "proyectos_reales.json"
    if ruta_mundo.exists():
        datos["mundo"] = json.loads(ruta_mundo.read_text(encoding="utf-8"))
    plantilla = (CODIGO / "visor" / "plantilla_visor.html").read_text(encoding="utf-8")
    contorno = (CODIGO / "visor" / "colombia.json").read_text(encoding="utf-8")
    html = plantilla.replace(MARCA, json.dumps(datos, ensure_ascii=False)) \
                    .replace("/*__CONTORNO__*/null", contorno)
    destino = salida / "visor_subestaciones.html"
    destino.write_text(html, encoding="utf-8")
    pd.DataFrame(tabla).to_excel(salida / "tabla_subestaciones.xlsx", index=False)
    print(f"  -> {destino.relative_to(CODIGO)}  ({destino.stat().st_size / 1e6:.1f} MB)")
    print(f"  -> {(salida / 'tabla_subestaciones.xlsx').relative_to(CODIGO)}  ({len(tabla)} filas)")
    print("  Abre el HTML con doble clic (funciona sin internet).")


if __name__ == "__main__":
    main()
