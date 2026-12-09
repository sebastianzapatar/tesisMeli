"""Figura 2.4 — Cómo la intermitencia cambia la curva capacidad–confiabilidad.

Dos sitios sintéticos con la MISMA PSH y el mismo número medio de días
nublados; solo cambia cómo se agrupan esos días:

(a) Los días de déficit de un año en cada sitio. Arriba, días independientes
    (B ~ 0); abajo, días agrupados en rachas (B > 0).
(b) Curva capacidad–confiabilidad de los dos sitios (LPSP en escala log).
    En esa escala cada curva es casi una recta, LPSP = L0·exp(-E/kappa):
    el agrupamiento aplana la recta (kappa mayor), y para la misma meta
    (1 %) el sitio agrupado necesita más almacenamiento (flecha).
(c) La misma información leída al revés: almacenamiento E* para cada meta.
    Como E* = kappa·ln(L0/LPSP*), kappa es la pendiente, y la diferencia
    entre los sitios crece a medida que la meta es más exigente.

Datos: sitios sintéticos de sitios_ilustrativos.py simulados con el MISMO
simulador del pipeline (27 años, planta común 7.5D, demanda plana). Son
ilustrativos: NO son resultados de las 51 series.

Salida: capitulo_2/Efecto_intermitencia_curva.pdf
Qué editar: SITIOS_FIG (parámetros de agrupamiento), META, ANIO_MOSTRADO,
textos de las anotaciones.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import comun_tesis  # noqa: E402,F401  (agrega src/ al path)
from comun_tesis import AZUL_OSCURO  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FixedLocator, LogLocator, NullFormatter  # noqa: E402

import estilo  # noqa: E402
from sitios_ilustrativos import (AZUL, DEMANDA_MW, GRIS, Sitio, balance_mw, eventos_diarios,  # noqa: E402
                   ghi_sintetica, kappa_de, psh)
from estilo import etiqueta_panel, formatear_eje, guardar  # noqa: E402

# ----------------------------------------------------------------- PARÁMETROS
SITIOS_FIG = [
    (Sitio("Scattered", delta=0.0), "Scattered", GRIS),
    (Sitio("Clustered", delta=0.25, q=0.97), "Clustered", AZUL_OSCURO),
]
ANIOS = 27
SEMILLA = 42
CAPACIDADES = np.arange(0.0, 6001.0, 75.0)     # MWh (se muestran en h de demanda)
META = 0.01                                     # LPSP* marcada en (b)
METAS = np.logspace(np.log10(0.10), np.log10(0.005), 30)
ANIO_MOSTRADO = 3                               # año que se dibuja en (a)

# ----------------------------------------------------------------- GEOMETRÍA (pulgadas)
ALTO_A, ALTO_BC = 1.10, 2.05
Y_BC, SEP_V, ARRIBA = 0.74, 0.80, 0.10
SEP_H = 0.80


def e_para(lpsp: np.ndarray, cap_h: np.ndarray, meta: float) -> float:
    """Capacidad [h] que alcanza la meta, interpolando en log(LPSP)."""
    y = np.log(np.maximum(lpsp, 1e-12))
    i = int(np.argmax(lpsp <= meta))
    if i == 0:
        return float(cap_h[0])
    x0, x1, y0, y1 = cap_h[i - 1], cap_h[i], y[i - 1], y[i]
    return float(x0 + (np.log(meta) - y0) * (x1 - x0) / (y1 - y0))


def main() -> None:
    estilo.aplicar_estilo()
    cap_h = CAPACIDADES / DEMANDA_MW
    datos = []
    for sitio, nombre, color in SITIOS_FIG:
        ghi = ghi_sintetica(sitio, anios=ANIOS, semilla=SEMILLA)
        bal = balance_mw(ghi)
        ev = eventos_diarios(bal)
        lpsp, aj = kappa_de(bal, CAPACIDADES)
        kappa_h = aj.kappa_mwh / DEMANDA_MW
        l0 = aj.l0
        datos.append(dict(nombre=nombre, color=color, psh=psh(ghi), ev=ev, lpsp=lpsp,
                          kappa=kappa_h, l0=l0, e_meta=e_para(lpsp, cap_h, META)))
        print(f"  {nombre}: PSH={psh(ghi):.2f}  B={ev['B']:.2f}  M={ev['M']:.2f}  "
              f"kappa={kappa_h:.1f} h  E*(1%)={datos[-1]['e_meta']:.1f} h")

    # Solo el panel (a): los días de déficit de un año en cada sitio, con kappa y E*(1 %).
    alto_ej = 1.9
    alto = 0.55 + alto_ej + 0.12
    fig = plt.figure(figsize=(estilo.ANCHO, alto))
    ancho_util = estilo.ANCHO - estilo.MARGEN_IZQ - estilo.MARGEN_DER
    ax_a = fig.add_axes([estilo.MARGEN_IZQ / estilo.ANCHO, 0.55 / alto,
                         ancho_util / estilo.ANCHO, alto_ej / alto])
    d0 = 365 * ANIO_MOSTRADO
    for k, dd in enumerate(datos):
        y = 1 - k
        d = dd["ev"]["deficit_diario"][d0:d0 + 365]
        media = dd["ev"]["deficit_diario"].mean()
        evento = d > media
        ax_a.broken_barh([(j, 1) for j in np.flatnonzero(evento)], (y - 0.32, 0.64),
                         facecolors=dd["color"], edgecolors="none")
        ax_a.broken_barh([(0, 365)], (y - 0.32, 0.64), facecolors="none",
                         edgecolors="#c9c9c9", linewidth=0.5)
        ax_a.text(0, y + 0.36, rf"{dd['nombre']} deficit days ($B={dd['ev']['B']:.2f}$, PSH = {dd['psh']:.2f} h/day)",
                  va="bottom", ha="left", fontsize=8.5, color=dd["color"])
    ax_a.set_xlim(0, 365)
    ax_a.set_ylim(-0.4, 1.75)
    ax_a.set_yticks([])
    ax_a.set_xticks([0, 60, 120, 180, 240, 300, 365])
    ax_a.tick_params(axis="y", length=0)
    ax_a.tick_params(axis="x", direction="in", top=False)
    for s_ in ("top", "right", "left"):
        ax_a.spines[s_].set_visible(False)
    ax_a.grid(False)
    ax_a.set_xlabel("Day of the year")
    guardar(fig, "capitulo_2", "Efecto_intermitencia_curva")


if __name__ == "__main__":
    main()
