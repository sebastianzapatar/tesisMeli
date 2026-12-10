"""Figura 3.7 — De la curva teórica a la curva simulada: cómo kappa la estira.

(a) Curva teórica LPSP(E) = L0·exp(-E/kappa) (forma de Carlsson et al.): la
    capacidad que cumple una meta es E* = kappa·ln(L0/LPSP*).
(b) Curvas simuladas de cuatro sitios sintéticos con la MISMA PSH y distinto
    agrupamiento de los días de déficit (eje LPSP logarítmico). Cada curva
    sigue la forma teórica (línea discontinua = ajuste); más agrupamiento =>
    kappa mayor => la curva se estira hacia capacidades mayores.

Datos: sitios sintéticos de sitios_ilustrativos.py (ilustrativos, NO resultados de las 51 series).
Salida: capitulo_3/fig_estiramiento_curva.pdf y figuras/capitulo_3/datos_estiramiento.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # figuras/

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FixedLocator, LogLocator, NullFormatter, ScalarFormatter

from sitios_ilustrativos import (AZUL, DEMANDA_MW, COLORES_SITIOS, GRIS, SALIDA, SITIOS, Sitio, balance_mw, estilo,
                   etiqueta_panel, eventos_diarios, formatear_eje, ghi_sintetica, guardar,
                   kappa_de, psh)

CAPACIDADES = np.arange(0.0, 6001.0, 75.0)      # MWh
CAPS_CONJUNTO = np.arange(0.0, 6001.0, 150.0)
META = 0.01                                      # LPSP* marcada en (a)
METAS = np.logspace(-1, -3, 25)                  # metas para el panel (b)
ANIOS = 27
ANIOS_CONJUNTO = 15


def e_para(lpsp_curva: np.ndarray, capacidades: np.ndarray, meta: float) -> float:
    """Capacidad mínima simulada que alcanza la meta (interpolación en log)."""
    ok = lpsp_curva > 0
    y = np.log(np.maximum(lpsp_curva, 1e-12))
    if lpsp_curva[ok].min() > meta:
        return np.nan
    i = np.argmax(lpsp_curva <= meta)
    if i == 0:
        return float(capacidades[0])
    y0, y1 = y[i - 1], y[i]
    return float(capacidades[i - 1] + (np.log(meta) - y0) / (y1 - y0) * (capacidades[i] - capacidades[i - 1]))


# Proyectos reales: (nombre, "CO" = Colombia / "W" = mundo, E/D mínimo [h], E/D máximo [h] o None)
#  E/D = almacenamiento / (demanda diaria / 24)
#  Isla Grande: 1 404-1 929 kWh (ATESS; Presidencia 2025); demanda estimada 373 hogares x 8.05 kWh/d
#  Santa Cruz del Islote: 1 163.5 kWh (Rodríguez Urrego et al. 2015); 400-500 kWh/d (telemetría IPSE 2024)
#  Isla Múcura: 499.2 kWh (Rodríguez Urrego et al. 2015); 187-213 kWh/d (telemetría IPSE feb. 2024)
#  Alcatraz: 1 920 kWh (NREL 2017); 2 350 kWh/d (Univ. Washington 2008)
#  Minirredes públicas en India: 1-2 días de autonomía (ESMAP 2023)
#  Ta'u: 6 MWh para tres días sin sol (pv magazine 2016)
#  Tokelau: 2 304-3 168 kWh nominal; 660-985 kWh/d (MFAT 2013)
#  Práctica de diseño de sistemas aislados: 2-5 días de autonomía (GSES)
PROYECTOS = [
    ("Isla Grande (Colombia)", "CO", 1404 / (373 * 8.05 / 24), 1929 / (373 * 8.05 / 24)),
    ("Santa Cruz del Islote (Colombia)", "CO", 1163.5 / (500 / 24), 1163.5 / (400 / 24)),
    ("Isla Múcura (Colombia)", "CO", 499.2 / (213 / 24), 499.2 / (187 / 24)),
    ("Alcatraz Island (USA)", "W", 1920 / (2350 / 24), None),
    ("Public mini-grids (India)", "W", 24.0, 48.0),
    ("Ta'u (American Samoa, USA)", "W", 72.0, None),
    ("Tokelau atolls (New Zealand)", "W", 3168 / (985 / 24), 2592 / (715 / 24)),
    ("Off-grid design practice (Australia)", "W", 48.0, 120.0),
]


# Proyectos con déficit conocido o estimable:
# (nombre, país, E/D min, E/D max, LPSP min, LPSP max, marcador, x e y de la etiqueta)
#  Ta'u: cubre ~99 % de la demanda; regla de diseño: 3 días para 95 % de disponibilidad (PSH ~5)
#  Tokelau: 1 - fracción solar (nov. 2012-feb. 2013): Fakaofo 14 %, Nukunonu 9 %, Atafu 11 %
#  Alcatraz: 1 - (400 MWh/año FV / 858 MWh/año demanda) = 0.53; diésel enviado -75 % => 0.25
#  Santa Cruz del Islote: fracción de horas SIN servicio, 1 - (~11 h / 24 h) (telemetría IPSE 2024)
PUNTOS = [
    ("Ta'u (American Samoa, USA)", "W", 72.0, 72.0, 0.01, 0.01, "s", 110, 0.035),
    ("Off-grid design rule (USA)", "W", 72.0, 72.0, 0.05, 0.05, "D", 110, 0.065),
]


def main() -> None:
    from comun_tesis import AZUL_OSCURO
    colores = [AZUL_OSCURO if c == AZUL else c for c in COLORES_SITIOS]
    estilo.aplicar_estilo()
    alto_ej, y0, sep_h = 2.0, 0.80, 0.85
    y0_ab = y0
    alto = y0_ab + alto_ej + 0.55
    util = estilo.ANCHO - estilo.MARGEN_IZQ - estilo.MARGEN_DER - sep_h
    w = util / 2
    fig = plt.figure(figsize=(estilo.ANCHO, alto))
    ax_a = fig.add_axes([estilo.MARGEN_IZQ / estilo.ANCHO, y0_ab / alto, w / estilo.ANCHO, alto_ej / alto])
    ax_b = fig.add_axes([(estilo.MARGEN_IZQ + w + sep_h) / estilo.ANCHO, y0_ab / alto, w / estilo.ANCHO, alto_ej / alto])
    # Segunda figura: proyectos reales. (a) E/D de cada proyecto; (b) proyectos sobre las curvas.
    alto_c, alto_d, sep_v2 = 2.6, 2.2, 1.25
    alto2 = 0.80 + alto_d + sep_v2 + alto_c + 0.35
    fig2 = plt.figure(figsize=(estilo.ANCHO, alto2))
    izq_c = 2.35                                   # margen para los nombres de los proyectos
    ancho_c = (estilo.ANCHO - izq_c - estilo.MARGEN_DER) / estilo.ANCHO
    ax_c = fig2.add_axes([izq_c / estilo.ANCHO, (0.80 + alto_d + sep_v2) / alto2, ancho_c, alto_c / alto2])
    ax_d = fig2.add_axes([estilo.MARGEN_IZQ / estilo.ANCHO, 0.80 / alto2,
                          (estilo.ANCHO - estilo.MARGEN_IZQ - estilo.MARGEN_DER) / estilo.ANCHO, alto_d / alto2])
    curvas = []
    filas = []
    e_tesis = []

    META_B = 0.02                                  # meta marcada en ambos paneles
    # ---------------- (a) curva teórica -----------------------------------
    L0, K = 0.10, 40.0
    e = np.linspace(0, 300, 400)
    ax_a.plot(e, L0 * np.exp(-e / K), color=AZUL_OSCURO, lw=1.6)
    e_star = K * np.log(L0 / META_B)
    ax_a.axhline(META_B, color=GRIS, lw=0.9, ls="--")
    ax_a.plot([e_star, e_star], [0, META_B], color=GRIS, lw=0.9, ls="--")
    ax_a.plot(e_star, META_B, "o", ms=4.5, color=AZUL_OSCURO, zorder=3)
    ax_a.annotate("$E^*=\\kappa\\,\\ln(L_0/\\mathrm{LPSP}^*)$", (e_star, META_B), xytext=(95, 0.045),
                  fontsize=8.5, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.7))
    ax_a.text(0.96, 0.93, "$\\mathrm{LPSP}(E)=L_0\\,e^{-E/\\kappa}$", transform=ax_a.transAxes,
              ha="right", va="top", fontsize=9)
    ax_a.text(298, META_B + 0.002, "target LPSP$^*$ = 2%", ha="right", va="bottom", fontsize=7.5, color=GRIS)
    ax_a.set_title("Theoretical curve", fontsize=9, loc="left")

    # ---------------- (b) curvas simuladas: misma PSH, distinto agrupamiento -
    ax_b.axhline(META_B, color=GRIS, lw=0.9, ls="--")
    for sitio, color in zip(SITIOS, colores):
        g = ghi_sintetica(sitio, anios=ANIOS)
        b = balance_mw(g)
        ev = eventos_diarios(b)
        lpsp, aj = kappa_de(b, CAPACIDADES)
        k_h = aj.kappa_mwh / DEMANDA_MW
        e2 = e_para(lpsp, CAPACIDADES, META_B) / DEMANDA_MW
        e_tesis.append((e2, color))
        curvas.append((CAPACIDADES / DEMANDA_MW, lpsp, color, sitio.nombre))
        ax_b.plot(CAPACIDADES / DEMANDA_MW, lpsp, color=color, lw=1.6,
                  label=sitio.nombre)
        ax_b.plot(e2, META_B, "o", ms=4.5, color=color, mec="white", mew=0.6, zorder=4)
        filas.append(dict(panel="b", sitio=sitio.nombre, PSH=psh(g), B=ev["B"], M=ev["M"],
                          kappa_mwh=aj.kappa_mwh, L0=aj.l0, r2=aj.r2,
                          E_2pct_sim_h=e2,
                          E_1pct_sim_mwh=e_para(lpsp, CAPACIDADES, META),
                          E_1pct_exp_mwh=aj.capacidad_para(META)))
    ax_b.text(298, META_B + 0.002, "target LPSP$^*$ = 2%", ha="right", va="bottom", fontsize=7.5, color=GRIS)
    ax_b.set_title("Simulated sites with the same PSH", fontsize=9, loc="left")
    for ax in (ax_a, ax_b):
        ax.set_xlim(0, 300)
        ax.set_ylim(0, 0.12)
        ax.set_xticks([0, 100, 200, 300])
        formatear_eje(ax, xlabel="BESS capacity $E/D$ (h)", ylabel="LPSP")
        ax.grid(True)
        ax.set_axisbelow(True)
    fig.legend(*ax_b.get_legend_handles_labels(), loc="upper center", ncol=4, fontsize=7.5,
               bbox_to_anchor=(0.5, 1.0), columnspacing=1.5, handlelength=1.6)
    etiqueta_panel(ax_a, "(a)", debajo=0.45)
    etiqueta_panel(ax_b, "(b)", debajo=0.45)

    # ---------------- (c) E/D de proyectos reales frente a la tesis ---------
    n = len(PROYECTOS)
    e_min, e_max = min(e for e, _ in e_tesis), max(e for e, _ in e_tesis)
    ax_c.axvspan(e_min, e_max, color="#dde8f6", lw=0, zorder=0)
    for e, c in e_tesis:
        ax_c.axvline(e, color=c, lw=1.2, zorder=1)
    ax_c.text((e_min + e_max) / 2, n - 0.35, "This study: $E^*$ for LPSP = 2%\n(four synthetic sites)",
              ha="center", va="top", fontsize=7.5, color=AZUL_OSCURO, zorder=4,
              bbox=dict(facecolor="#dde8f6", edgecolor="none", pad=1.5))
    for i, (nombre, pais, lo, hi) in enumerate(PROYECTOS):
        y = n - 1 - i - 0.6
        c = AZUL_OSCURO if pais == "CO" else GRIS
        if hi is None:
            ax_c.plot(lo, y, "o", ms=6, color=c, zorder=3)
        else:
            ax_c.plot([lo, hi], [y, y], color=c, lw=4, solid_capstyle="round", zorder=3)
    ax_c.set_yticks([n - 1 - i - 0.6 for i in range(n)], [p[0] for p in PROYECTOS], fontsize=7.5)
    for t, p in zip(ax_c.get_yticklabels(), PROYECTOS):
        t.set_color(AZUL_OSCURO if p[1] == "CO" else "#444444")
    ax_c.set_ylim(-1.0, n + 0.15)
    ax_c.set_xlim(0, 150)
    ax_c.set_xticks([0, 24, 48, 72, 96, 120, 144])
    ax_c.tick_params(axis="y", length=0, right=False)
    ax_c.set_xlabel("Battery capacity relative to the mean demand $E/D$ (h)")
    ax_c.grid(True, axis="x")
    ax_c.grid(False, axis="y")
    ax_c.set_axisbelow(True)
    ax_c.set_title("Real projects in Colombia (blue) and elsewhere (gray)", fontsize=9, loc="left")
    etiqueta_panel(ax_c, "(a)", debajo=0.45)

    # (b) proyectos con LPSP conocida o estimable, con el MISMO formato del panel (b) de la F16
    for x, y, c, nombre in curvas:
        ax_d.plot(x, y, color=c, lw=1.6, label=nombre)
    YMAX = 0.12
    fuera = []
    for nombre, pais, x0, x1, y0p, y1p, mk, xt, yt in PUNTOS:
        c = AZUL_OSCURO if pais == "CO" else "#333333"
        xm, ym = (x0 + x1) / 2, (y0p + y1p) / 2
        if ym > YMAX:      # fuera de escala: flecha en el borde superior y etiqueta con el valor
            ax_d.annotate("", (xm, YMAX), xytext=(xm, YMAX - 0.014),
                          arrowprops=dict(arrowstyle="-|>", color=c, lw=1.2), zorder=5)
            rango = f"{y0p:.2f}–{y1p:.2f}" if y1p > y0p else f"{ym:.2f}"
            fuera.append((nombre, rango, c))
            ax_d.text(xm + 2.5, YMAX - 0.007, f"({len(fuera)})", fontsize=7.5, color=c, va="center")
            continue
        if x1 > x0:
            ax_d.plot([x0, x1], [ym, ym], color=c, lw=1.2, zorder=4)
        if y1p > y0p:
            ax_d.plot([xm, xm], [y0p, min(y1p, YMAX)], color=c, lw=1.2, zorder=4)
        ax_d.plot(xm, ym, mk, ms=6.5, color=c, mfc="white", mew=1.2, zorder=5)
        ax_d.annotate(nombre, (xm, ym), xytext=(xt, yt), fontsize=7.5, va="center", color=c,
                      arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.6, shrinkB=5))
    for k, (nombre, rango, c) in enumerate(fuera):
        ax_d.text(298, YMAX - 0.006 - 0.009 * k, f"({k + 1}) {nombre}: LPSP ≈ {rango}, off scale",
                  fontsize=7.5, color=c, ha="right", va="center")
    ax_d.set_xlim(0, 300)
    ax_d.set_ylim(0, YMAX)
    ax_d.set_xticks([0, 100, 200, 300])
    formatear_eje(ax_d, xlabel="BESS capacity $E/D$ (h)", ylabel="LPSP")
    ax_d.grid(True)
    ax_d.set_axisbelow(True)
    ax_d.set_title("Real projects on the simulated curves (same PSH sites)", fontsize=9, loc="left")
    fig2.legend(*ax_d.get_legend_handles_labels(), loc="lower center", ncol=4, fontsize=7.5,
                bbox_to_anchor=(0.5, (0.80 + alto_d + 0.22) / alto2), columnspacing=1.5, handlelength=1.6)
    etiqueta_panel(ax_d, "(b)", debajo=0.45)
    guardar(fig2, "capitulo_3", "fig_proyectos_reales")

    guardar(fig, "capitulo_3", "fig_estiramiento_curva")
    df = pd.DataFrame(filas)
    df.to_csv(SALIDA / "capitulo_3" / "datos_estiramiento.csv", index=False)
    print(df.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
