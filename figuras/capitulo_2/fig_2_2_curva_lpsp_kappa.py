"""Figura 2.2 — Forma de la curva capacidad–confiabilidad y significado de κ.

(a) LPSP(E) = L0·exp(−E/κ) en escala LINEAL, como la presentan Carlsson y
    Redner (2023): la LPSP cae rápido con las primeras horas de batería y
    cada hora adicional rinde cada vez menos. Se marca κ en la curva central
    (la LPSP cae a L0/e).
(b) Las mismas curvas en escala semilogarítmica: rectas de pendiente −1/κ;
    los puntos marcan la capacidad que cumple cada meta.
(c) Capacidad requerida E* = κ·ln(L0/LPSP*) en función de la meta: rectas
    cuya pendiente es κ.

Curvas ANALÍTICAS (no son resultados).
Salida: capitulo_2/Curva_LPSP_kappa.pdf
Editar L0, KAPPAS y METAS.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
from matplotlib.ticker import LogLocator, NullLocator  # noqa: E402

from comun_tesis import AZUL_OSCURO as AZUL, GRIS, NARANJA, VERDE, guardar  # noqa: E402
from estilo import etiqueta_panel, formatear_eje  # noqa: E402

L0 = 0.30                          # LPSP sin almacenamiento adicional
KAPPAS = [(6.0, VERDE), (12.0, AZUL), (24.0, NARANJA)]   # h de demanda
METAS = [0.05, 0.02, 0.01]
K_MARCA = 12.0                     # curva en la que se marca κ en el panel (a)


def main() -> None:
    import estilo
    fig, a = estilo.crear_figura(ncols=1, alto_ejes=2.6, margen_inf=0.55)
    e = np.linspace(0, 100, 500)
    for k, color in KAPPAS:
        a.plot(e, L0 * np.exp(-e / k), color=color, lw=1.6, label=f"$\\kappa$ = {k:.0f} h")
    # Marcas sobre la curva de kappa = 12 h: en E = kappa la LPSP cae a L0/e,
    # en E = 2 kappa a L0/e^2: cada kappa horas adicionales divide la LPSP por e.
    for n, txt in ((1, "$E=\\kappa$: LPSP falls to $L_0/e$"),):
        x, y = n * K_MARCA, L0 * np.exp(-n)
        a.plot([x, x], [0, y], color=GRIS, lw=0.9, ls="--")
        a.plot([0, x], [y, y], color=GRIS, lw=0.9, ls="--")
        a.plot(x, y, "o", ms=4, color=AZUL, zorder=3)
        a.annotate(txt, (x, y), xytext=(x + 14, y + 0.045), fontsize=8.5,
                   arrowprops=dict(arrowstyle="->", color=GRIS, lw=0.8))
    a.text(0.97, 0.93, "$\\mathrm{LPSP}(E)=L_0\\,e^{-E/\\kappa}$", transform=a.transAxes,
           ha="right", va="top", fontsize=10)
    a.set_xlim(0, 100)
    a.set_ylim(0, 0.32)
    formatear_eje(a, "Storage $E$ [h of demand]", "LPSP")
    a.legend(loc="center right", fontsize=8.5, handlelength=1.4)
    guardar(fig, "capitulo_2", "Curva_LPSP_kappa")


if __name__ == "__main__":
    main()
