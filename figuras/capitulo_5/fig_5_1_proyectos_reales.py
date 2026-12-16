"""Figura 5.1 — Comparación con proyectos y valores reales.

(a) Horas de batería por MW firme: las 51 subestaciones (mediana y rango
    intercuartil de E* para LPSP de 5, 2 y 1 % con la planta común, y del
    sistema de mínimo costo) frente a proyectos reales. En los proyectos
    firmes las horas son energía / potencia firme; en los de servicio de
    red o desplazamiento, la duración de la batería (energía / potencia).
(b) Costo por MWh servido: costo nivelado con planta común y de mínimo
    costo, y costo de cada MWh de ENS evitado con batería, frente al precio
    del producto híbrido de la subasta 2026 y al costo del racionamiento.

Datos: 10_costo_planta_comun.xlsx, 10_minimo_costo.xlsx y
codigo/visor/proyectos_reales.json. Salida: capitulo_5/fig_proyectos_reales.pdf
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # figuras/

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

import estilo
from resultados import AZUL, GRIS, NARANJA, RESULTADOS, etiqueta_panel, guardar, leer_resultado

PROYECTOS = RESULTADOS.parents[1] / "visor" / "proyectos_reales.json"
METAS = [0.05, 0.02, 0.01]
OSCURO = "#14213D"
COLOR_TIPO = {"firme": NARANJA, "desplazamiento": "#7FAF6A", "servicio": "#8FA6C4"}
NOMBRE_EN = {"Masdar–EWEC 24/7": "Masdar–EWEC (UAE)", "Ta'u": "Ta'u (Am. Samoa)",
             "Tongliao": "Tongliao (China)", "Bosques Solares de los Llanos 8": "Bosques Solares 8 (Colombia)",
             "Hornsdale Power Reserve": "Hornsdale (Australia)", "UPME STR 01-2021, Atlántico": "UPME STR 01-2021 (Colombia)",
             "Termozipa": "Termozipa (Colombia)"}
BASE_EN = {"firme": "per firm MW", "servicio": "duration E/P", "desplazamiento": "duration E/P"}


def cuartiles(v):
    v = np.asarray(v, dtype=float)
    v = v[np.isfinite(v)]
    return np.percentile(v, [25, 50, 75])


def barras(ax, filas):
    """filas: (etiqueta, mediana, q25, q75, color) o ("", None, ...) como separador."""
    y = np.arange(len(filas))[::-1]
    for yi, (et, m, lo, hi, c) in zip(y, filas):
        if m is None:
            ax.text(-0.01, yi, et, transform=ax.get_yaxis_transform(), ha="right", va="center",
                    fontsize=7.5, fontweight="bold", color="#5B6577")
            continue
        ax.barh(yi, m, height=0.62, color=c, alpha=0.9 if c != OSCURO else 0.8, zorder=2)
        if lo is not None:
            ax.plot([lo, hi], [yi, yi], color="k", lw=1.1, zorder=3)
            ax.plot([lo, lo], [yi - 0.18, yi + 0.18], color="k", lw=1.1, zorder=3)
            ax.plot([hi, hi], [yi - 0.18, yi + 0.18], color="k", lw=1.1, zorder=3)
        txt = f"{m:,.0f}" if m >= 10 else f"{m:.1f}"
        ax.text((hi if hi is not None else m) * 1.12, yi, txt, va="center", fontsize=7, zorder=5,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    ax.set_yticks([yi for yi, f in zip(y, filas) if f[1] is not None],
                  [f[0] for f in filas if f[1] is not None], fontsize=7.5)
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}" if v >= 1 else f"{v:g}"))
    ax.tick_params(axis="x", which="both", top=False)
    ax.set_ylim(-0.7, len(filas) - 0.3)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", which="major", color=estilo.GRIS_REJILLA, lw=estilo.GROSOR_REJILLA, zorder=0)
    ax.grid(axis="y", visible=False)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)


def main() -> None:
    estilo.aplicar_estilo()
    costo = leer_resultado("10_costo_planta_comun.xlsx")
    minimo = leer_resultado("10_minimo_costo.xlsx")
    mundo = json.loads(PROYECTOS.read_text(encoding="utf-8"))
    dem = 20.0

    def por_meta(df, col_meta, col, escala=1.0):
        return {m: cuartiles(df[np.isclose(df[col_meta], m)][col] * escala) for m in METAS}

    e_comun = por_meta(costo, "meta_lpsp", "e_star_sim_mwh", 1 / dem)
    e_min = por_meta(minimo, "objetivo_lpsp", "e_bess_mwh", 1 / dem)
    l_comun = por_meta(costo, "meta_lpsp", "lcoe_usd_mwh")
    l_min = por_meta(minimo, "objetivo_lpsp", "lcoe_usd_mwh")
    c_marg = por_meta(costo, "meta_lpsp", "costo_marginal_usd_mwh_ens")

    filas_a = [("This study", None, None, None, None)]
    for m in METAS:
        q = e_comun[m]
        filas_a.append((f"Common plant, LPSP {m:.0%}", q[1], q[0], q[2], OSCURO))
    for m in METAS:
        q = e_min[m]
        filas_a.append((f"Least cost, LPSP {m:.0%}", q[1], q[0], q[2], AZUL))
    filas_a.append(("Real projects", None, None, None, None))
    proy = sorted([p for p in mundo["proyectos"] if p.get("horas")], key=lambda p: -p["horas"])
    for p in proy:
        base = "3 days of its load" if p["nombre"] == "Ta'u" else BASE_EN[p["tipo"]]
        et = f"{NOMBRE_EN.get(p['nombre'], p['nombre'])}, {base}"
        filas_a.append((et, p["horas"], None, None, COLOR_TIPO[p["tipo"]]))

    filas_b = [("This study", None, None, None, None)]
    for m in METAS:
        q = l_min[m]
        filas_b.append((f"Least-cost LCOE, LPSP {m:.0%}", q[1], q[0], q[2], AZUL))
    for m in METAS:
        q = l_comun[m]
        filas_b.append((f"Common-plant LCOE, LPSP {m:.0%}", q[1], q[0], q[2], OSCURO))
    for m in METAS:
        q = c_marg[m]
        filas_b.append((f"Cost of ENS avoided, LPSP {m:.0%}", q[1], q[0], q[2], GRIS))

    izq, der, ancho = 2.35, 0.35, estilo.ANCHO
    h_a, h_b = 0.24 * len(filas_a), 0.24 * len(filas_b)
    sep, abajo, arriba = 0.95, 0.75, 0.15
    alto = abajo + h_b + sep + h_a + arriba
    fig = plt.figure(figsize=(ancho, alto))
    ax_a = fig.add_axes([izq / ancho, (abajo + h_b + sep) / alto, (ancho - izq - der) / ancho, h_a / alto])
    ax_b = fig.add_axes([izq / ancho, abajo / alto, (ancho - izq - der) / ancho, h_b / alto])

    barras(ax_a, filas_a)
    ax_a.set_xlim(0.3, 300)
    ax_a.set_xlabel("Battery energy (hours of firm power or of rated battery power)")
    ax_a.legend(handles=[Patch(color=OSCURO, alpha=0.8, label="This study, common plant"),
                         Patch(color=AZUL, label="This study, least cost"),
                         Patch(color=NARANJA, label="Firm supply"),
                         Patch(color=COLOR_TIPO["desplazamiento"], label="Energy shifting"),
                         Patch(color=COLOR_TIPO["servicio"], label="Grid service")],
                loc="lower right", fontsize=6.3, handlelength=1.0, frameon=False)
    etiqueta_panel(ax_a, "(a)", debajo=0.55)

    barras(ax_b, filas_b)
    precios = {p["nombre"]: p["usd_mwh"] for p in mundo["precios"]}
    subasta = next(v for k, v in precios.items() if "subasta" in k.lower())
    voll = next(v for k, v in precios.items() if "voll" in k.lower())
    lineas = [(subasta, f"2026 auction ≈ {subasta:.0f}", "#3D6B2A"), (voll, f"VoLL {voll:.0f}", "#B03A2E")]
    red = next((v for k, v in precios.items() if "tarifa de la red" in k.lower()), None)
    if red is not None:   # valor de la ENS vigente (economia.valor_ens = "red")
        lineas.insert(1, (red, f"Grid tariff {red:.0f}", "#5B6577"))
    for v, txt, c in lineas:
        ax_b.axvline(v, color=c, ls="--", lw=1.0, zorder=1)
        ax_b.text(v * 1.06, len(filas_b) - 1, txt, color=c, fontsize=6.5, va="center")
    ax_b.set_xlim(50, 30000)
    ax_b.set_xlabel("USD per MWh")
    etiqueta_panel(ax_b, "(b)", debajo=0.55)

    guardar(fig, "capitulo_5", "fig_proyectos_reales")


if __name__ == "__main__":
    main()
