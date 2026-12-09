"""Figura 2.4 — Escalas temporales de la variabilidad FV y criterio de dimensionamiento asociado.

Cada fila es un fenómeno con el rango de duraciones en que actúa (eje de
tiempo logarítmico) y, debajo, el criterio de dimensionamiento y la
variable de diseño que suele determinar. La fila resaltada es la escala que
aborda esta tesis. Las líneas verticales marcan el paso de simulación (1 h)
y la resolución de los eventos de déficit (1 día).

Síntesis conceptual del capítulo 2 (no son datos). Para editar, cambiar FILAS.
Salida: salida/capitulo_2/Escalas_temporales.pdf
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import estilo  # noqa: E402
from comun_tesis import AZULES, GRIS, TINTA, guardar  # noqa: E402

S, MIN, H, DIA, SEM, MES, ANIO = 1, 60, 3600, 86400, 7 * 86400, 30 * 86400, 365 * 86400

# (fenómeno, desde [s], hasta [s], criterio -> variable de diseño, color, resaltar,
#  alineación del texto: "izq" = empieza donde empieza la barra, "der" = termina donde termina)
FILAS = [
    ("Cloud transients", 1 * S, 1 * H,
     "Power rating", AZULES[3], False, "izq"),
    ("Day–night cycle", 6 * H, 1 * DIA,
     "Hours of storage", AZULES[2], False, "der"),
    ("Clustered deficit days", 1 * DIA, 4 * SEM,
     "Energy capacity (this thesis)", AZULES[0], True, "der"),
    ("Seasons, ENSO", 2 * MES, 5 * ANIO,
     "Long-duration storage", AZULES[1], False, "der"),
]
MARCAS = [(1 * S, "1 s"), (1 * MIN, "1 min"), (1 * H, "1 h"), (1 * DIA, "1 day"),
          (1 * MES, "1 month"), (1 * ANIO, "1 year")]
IZQ = 1.55


def main() -> None:
    estilo.aplicar_estilo()
    n = len(FILAS)
    alto_ej = 0.62 * n
    alto = 0.55 + alto_ej + 0.15
    fig = plt.figure(figsize=(estilo.ANCHO, alto))
    ax = fig.add_axes([IZQ / estilo.ANCHO, 0.55 / alto,
                       (estilo.ANCHO - IZQ - 0.25) / estilo.ANCHO, alto_ej / alto])
    ax.set_xscale("log")
    ax.set_xlim(0.5, 8 * ANIO)
    ax.set_ylim(-0.6, n - 0.25)
    ys = np.arange(n)[::-1]
    for y, (nombre, a, b, texto, color, resaltar, alin) in zip(ys, FILAS):
        if resaltar:
            ax.axhspan(y - 0.48, y + 0.42, color="#dde8f6", lw=0, zorder=0)
        ax.plot([a, b], [y + 0.12, y + 0.12], color=color, lw=7, solid_capstyle="butt")
        x_txt, ha = (a, "left") if alin == "izq" else (b, "right")
        ax.text(x_txt, y - 0.22, texto, ha=ha, va="center", fontsize=7.8, color=TINTA,
                fontweight="bold" if resaltar else "normal",
                bbox=dict(facecolor="#dde8f6" if resaltar else "white", edgecolor="none", pad=0.6))
    ax.set_yticks(ys, [f[0] for f in FILAS], fontsize=8.5)
    ax.set_xticks([m[0] for m in MARCAS], [m[1] for m in MARCAS], fontsize=8)
    ax.minorticks_off()
    ax.grid(True)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, right=False)
    ax.tick_params(axis="x", top=False)
    ax.set_xlabel("Duration of the fluctuation or deficit", fontsize=9)
    guardar(fig, "capitulo_2", "Escalas_temporales")


if __name__ == "__main__":
    main()
