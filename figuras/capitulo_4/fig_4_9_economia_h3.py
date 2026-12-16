"""Figura 4.9 — Costos separados, duración de la batería, vertimiento y sensibilidad (hito H3).

(a) Costo por MWh servido separado en planta FV, batería y energía no
    suministrada (valor de la ENS × ENS), para la planta común (7,5D, solo batería) y el
    sistema de mínimo costo, por meta: mediana de los 51 sitios (T08).
(b) Costo anual relativo al de una batería de 4 h cuando la duración E/P
    cambia, con la planta de mínimo costo fija: mediana y rango
    intercuartílico de los 51 sitios, por meta (T09a).
(c) Potencia FV de mínimo costo y costo neto por MWh servido cuando el
    vertimiento se vende a 0, 46 y 92 USD/MWh, meta de 2 % (T09d).
(d) Diagrama de tornado: cambio del costo total de mínimo costo por MWh
    servido al variar ±30 % cada parámetro, meta de 2 %, mediana de los
    sitios (T11).

Datos: 17_economia_h3.xlsx. Salida: capitulo_4/fig_economia_h3.pdf
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # figuras/

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
from matplotlib.ticker import NullLocator

from resultados import (AZUL, GRIS, NARANJA, RESULTADOS, VERDE, etiqueta_panel, formatear_eje,
                        guardar, rejilla)

METAS = [(0.05, VERDE, "5%"), (0.02, AZUL, "2%"), (0.01, NARANJA, "1%")]


def main() -> None:
    x = pd.ExcelFile(RESULTADOS / "17_economia_h3.xlsx")
    t08 = x.parse("T08_costos")
    dur = x.parse("T09_duracion")
    vt = x.parse("T09_vertimiento")
    t11 = x.parse("T11_sensibilidad")

    fig, ejes = rejilla(2, 2, alto_ej=1.75, sep_v=0.85, y0=0.75, arriba=0.45)
    (ax_a, ax_b), (ax_c, ax_d) = ejes

    # (a) costos apilados por MWh servido
    med = t08.groupby(["sistema", "meta_lpsp"])[["lcoe_pv_usd_mwh", "lcoe_bess_usd_mwh",
                                                  "costo_ens_usd_mwh"]].median()
    pos, etiquetas = [], []
    k = 0
    for meta, _, nom in METAS:
        for sis, abrev in (("planta_comun", "C"), ("minimo_costo", "L")):
            v = med.loc[(sis, meta)]
            base = 0.0
            for col, color in (("lcoe_pv_usd_mwh", "#E8B04B"), ("lcoe_bess_usd_mwh", AZUL),
                               ("costo_ens_usd_mwh", GRIS)):
                ax_a.bar(k, v[col], bottom=base, color=color, width=0.7, edgecolor="white", lw=0.4)
                base += v[col]
            pos.append(k); etiquetas.append(f"{abrev}\n{nom}")
            k += 1
        k += 0.6
    ax_a.set_xticks(pos, etiquetas, fontsize=7)
    ax_a.legend(handles=[Patch(color=c, label=n) for n, c in (("PV plant", "#E8B04B"), ("BESS", AZUL),
                                                              ("ENS cost", GRIS))],
                loc="upper left", fontsize=6.8, ncol=3, handlelength=1.0, columnspacing=0.8)
    ax_a.set_ylim(0, 520)
    formatear_eje(ax_a, xlabel="C: common plant · L: least cost",
                  ylabel="Cost (USD/MWh served)", menores_x=NullLocator())
    ax_a.tick_params(axis="x", which="both", top=False, bottom=False)
    etiqueta_panel(ax_a, "(a)", debajo=0.50)

    # (b) costo relativo según la duración
    ok = dur[dur.alcanzable == True].copy()
    base = ok[ok.duracion_h == 4.0].set_index(["Serie", "meta_lpsp"]).costo_anual_musd
    ok["rel"] = ok.apply(lambda r: r.costo_anual_musd / base[(r.Serie, r.meta_lpsp)], axis=1)
    for meta, color, nom in METAS:
        g = ok[ok.meta_lpsp == meta].groupby("duracion_h").rel
        q = g.quantile([0.25, 0.5, 0.75]).unstack()
        ax_b.fill_between(q.index, q[0.25], q[0.75], color=color, alpha=0.18, lw=0)
        ax_b.plot(q.index, q[0.5], "o-", color=color, ms=3.5, lw=1.4, label=nom)
    ax_b.axhline(1.0, color="k", lw=0.8, ls="--")
    ax_b.set_xticks([4, 8, 12, 16, 20])
    formatear_eje(ax_b, xlabel="BESS duration $E/P$ (h)", ylabel="Annual cost / cost at 4 h",
                  menores_x=NullLocator())
    ax_b.legend(loc="upper left", fontsize=7, title="LPSP$^*$", title_fontsize=7)
    etiqueta_panel(ax_b, "(b)", debajo=0.50)

    # (c) valor del vertimiento: costo neto y planta de mínimo costo
    precios = sorted(vt.precio_vertimiento.unique())
    for meta, color, nom in METAS:
        g = vt[vt.meta_lpsp == meta].groupby("precio_vertimiento")
        c = g.costo_neto_usd_mwh.median()
        p = g.p_pv_xD.median()
        ax_c.plot(precios, c.values, "o-", color=color, ms=4, lw=1.4, label=nom)
        for xx, yy, pp in zip(precios, c.values, p.values):
            ax_c.annotate(f"{pp:g}$D$", (xx, yy), textcoords="offset points", xytext=(4, 4),
                          fontsize=6.5, color=color)
    ax_c.set_xticks(precios)
    ax_c.set_xlim(-8, 108)
    formatear_eje(ax_c, xlabel="Price of curtailed energy (USD/MWh)",
                  ylabel="Net cost (USD/MWh served)", menores_x=NullLocator())
    ax_c.legend(loc="lower left", fontsize=7, title="LPSP$^*$", title_fontsize=7)
    etiqueta_panel(ax_c, "(c)", debajo=0.50)

    # (d) tornado, meta 2 %
    s = t11[t11.meta_lpsp == 0.02].groupby("caso", sort=False).cambio_costo_total_usd_mwh.median()
    ens = ("Grid price", "Precio de la red") if "Precio de la red −30 %" in s.index else ("VoLL", "VoLL")
    nombres = [("Discount rate", "Tasa de descuento"), ("PV CAPEX", "CAPEX FV"),
               ("BESS CAPEX", "CAPEX batería"), ens]
    for i, (en, es) in enumerate(nombres):
        lo, hi = s[f"{es} −30 %"] * 100, s[f"{es} +30 %"] * 100
        ax_d.barh(i, lo, color=AZUL, height=0.6)
        ax_d.barh(i, hi, color=NARANJA, height=0.6)
        ax_d.text(lo - 1, i, f"{lo:.0f}%", ha="right", va="center", fontsize=7)
        ax_d.text(hi + 1, i, f"+{hi:.0f}%", ha="left", va="center", fontsize=7)
    ax_d.set_yticks([])
    for i, (en, _) in enumerate(nombres):
        ax_d.text(-27, i - 0.42, en, fontsize=7, va="bottom", ha="left")
    ax_d.axvline(0, color="k", lw=0.8)
    ax_d.set_xlim(-28, 28)
    ax_d.set_ylim(3.6, -0.75)
    ax_d.legend(handles=[Patch(color=AZUL, label="−30 %"), Patch(color=NARANJA, label="+30 %")],
                loc="lower right", fontsize=7)
    formatear_eje(ax_d, xlabel="Change in total cost (%)", ylabel="", menores_y=NullLocator())
    ax_d.tick_params(axis="y", which="both", left=False, right=False)
    etiqueta_panel(ax_d, "(d)", debajo=0.50)

    guardar(fig, "capitulo_4", "fig_economia_h3")


if __name__ == "__main__":
    main()
