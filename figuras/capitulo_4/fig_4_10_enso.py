"""Figura 4.10 — Intermitencia, confiabilidad y ENSO (hito H4, T13).

(a) RONI medio de cada año ENSO (julio a junio) coloreado por fase y
    anomalía mediana de la PSH de los 51 sitios en ese año.
(b) Anomalía anual de la PSH por fase: distribución de los sitio-años.
(c) Anomalía anual de B por fase.
(d) LPSP anual de la batería dimensionada para el 2 % del registro
    completo (despacho directo, R1), por fase: distribución de los
    sitio-años, con la meta como línea de referencia.

Datos: 18_enso_h4.xlsx (hoja T13_anual). Salida: capitulo_4/fig_enso.pdf
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # figuras/

import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import NullLocator

from resultados import AZUL, GRIS, NARANJA, RESULTADOS, etiqueta_panel, formatear_eje, guardar, rejilla

FASES = [("El Nino", "El Niño", NARANJA), ("Neutral", "Neutral", GRIS), ("La Nina", "La Niña", AZUL)]
COLOR = {f: c for f, _, c in FASES}


def cajas(ax, an, col, escala=1.0):
    datos = [an[an.fase == f][col].dropna().to_numpy() * escala for f, _, _ in FASES]
    bp = ax.boxplot(datos, widths=0.55, patch_artist=True, showfliers=False,
                    medianprops=dict(color="k", lw=1.2), whiskerprops=dict(lw=0.8), capprops=dict(lw=0.8))
    for caja, (_, _, c) in zip(bp["boxes"], FASES):
        caja.set(facecolor=c, alpha=0.45, lw=0.8)
    ax.set_xticks([1, 2, 3], [n for _, n, _ in FASES], fontsize=7.5)
    ax.tick_params(axis="x", which="both", top=False, bottom=False)
    return datos


def main() -> None:
    an = pd.read_excel(RESULTADOS / "18_enso_h4.xlsx", sheet_name="T13_anual")

    fig, ejes = rejilla(2, 2, alto_ej=1.75, sep_v=0.85, y0=0.75, arriba=0.45)
    (ax_a, ax_b), (ax_c, ax_d) = ejes

    # (a) RONI por año y anomalía mediana de PSH
    anual = an.groupby("anio_enso").agg(roni=("roni_medio", "first"), fase=("fase", "first"),
                                        anom=("anom_PSH", "median")).reset_index()
    x = np.arange(len(anual))
    ax_a.bar(x, anual.roni, color=[COLOR[f] for f in anual.fase], width=0.75, alpha=0.75)
    ax_a.plot(x, anual.anom * 5, "k.-", lw=0.9, ms=3)
    ax_a.axhline(0, color="k", lw=0.6)
    ax_a.set_xticks(x[::4], [a[:4] for a in anual.anio_enso[::4]], fontsize=7)
    ax_a.set_ylim(-1.3, 2.4)
    ax_a.legend(handles=[Patch(color=c, alpha=0.75, label=n) for _, n, c in FASES]
                + [Line2D([], [], color="k", marker=".", lw=0.9, label="PSH anomaly × 5 (h/day)")],
                loc="upper left", fontsize=6.3, ncol=2, handlelength=1.2, columnspacing=0.8)
    formatear_eje(ax_a, xlabel="ENSO year (July–June)", ylabel="Mean RONI (°C)", menores_x=NullLocator())
    etiqueta_panel(ax_a, "(a)", debajo=0.50)

    # (b) anomalía de PSH
    cajas(ax_b, an, "anom_PSH")
    ax_b.axhline(0, color="k", lw=0.6, ls="--")
    formatear_eje(ax_b, xlabel="ENSO phase", ylabel="PSH anomaly (h/day)", menores_x=NullLocator())
    etiqueta_panel(ax_b, "(b)", debajo=0.50)

    # (c) anomalía de B
    cajas(ax_c, an, "anom_B")
    ax_c.axhline(0, color="k", lw=0.6, ls="--")
    formatear_eje(ax_c, xlabel="ENSO phase", ylabel="Burstiness anomaly $\\Delta B$", menores_x=NullLocator())
    etiqueta_panel(ax_c, "(c)", debajo=0.50)

    # (d) LPSP anual con la batería del 2 %
    cajas(ax_d, an, "lpsp_R1_2", escala=100)
    ax_d.axhline(2.0, color="k", lw=0.8, ls="--")
    ax_d.text(0.55, 2.08, "target", fontsize=6.5, va="bottom", ha="left")
    formatear_eje(ax_d, xlabel="ENSO phase", ylabel="Annual LPSP (%)", menores_x=NullLocator())
    etiqueta_panel(ax_d, "(d)", debajo=0.50)

    guardar(fig, "capitulo_4", "fig_enso")


if __name__ == "__main__":
    main()
