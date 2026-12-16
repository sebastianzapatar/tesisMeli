"""Figura 4.11 — Comprar y vender a la red: ¿qué configuración conviene?

(a) Costo neto por MWh de demanda de la mejor opción de cada mercado, libre y
    con las metas de firmeza (mediana de los sitios). La línea es la tarifa:
    lo que cuesta abastecer la demanda solo con la red.
(b) Número de sitios en que la mejor opción libre es solo red, FV + red o
    FV + BESS + red, por mercado.
(c) Mapa de decisión: ahorro mediano frente a solo red según el precio de
    compra y el de venta (sin meta). El recuadro es el caso base.
(d) Sensibilidad de un parámetro a la vez sobre el mercado base, sin meta:
    ahorro mediano frente a solo red (si la batería no entra al óptimo, su
    línea queda plana y puede tapar la del precio de venta).
(e) La misma sensibilidad con la meta de 2 %: costo neto mediano.
(f) Sitios en que la batería entra al óptimo libre según su CAPEX (con su
    O&M), como fracción del actual.

Datos: 21_escenarios_red.xlsx (paso 21). Para ver la figura con los sitios
sintéticos de experimentos/escenarios_red_sintetico.py:
    python figuras/capitulo_4/fig_4_11_escenarios_red.py <ruta al xlsx> <nombre de salida>
Salida: capitulo_4/fig_escenarios_red.pdf
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # figuras/

import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator, NullLocator

from resultados import (AZUL, CFG, GRIS, NARANJA, RESULTADOS, VERDE, barra_color, etiqueta_panel,
                        formatear_eje, guardar, rejilla)

COLOR_CONF = {"Solo red": GRIS, "FV + red": "#E8B04B", "FV + BESS + red": AZUL}
NOMBRE_CONF = {"Solo red": "Grid only", "FV + red": "PV + grid", "FV + BESS + red": "PV + BESS + grid"}
NOMBRE_MERCADO = {"Aislado (VoLL, sin venta)": "Off-\ngrid", "Red, sin venta": "No\nsales",
                  "Red, venta a bolsa": "Spot", "Red, venta a precio de subasta": "Auct.",
                  "Red, medición neta (venta = tarifa)": "Net\nmeter"}
RESTRICCIONES = [("libre", NARANJA, "No target"), ("LPSP ≤ 5 %", VERDE, "LPSP ≤ 5%"),
                 ("LPSP ≤ 2 %", AZUL, "LPSP ≤ 2%"), ("LPSP ≤ 1 %", "#14213D", "LPSP ≤ 1%")]
PARAMETROS = {"Precio de compra": ("Purchase price", NARANJA), "Precio de venta": ("Sale price", VERDE),
              "CAPEX FV": ("PV CAPEX", "#E8B04B"), "CAPEX batería": ("BESS CAPEX", AZUL),
              "Tasa de descuento": ("Discount rate", GRIS)}


def main(ruta: Path = RESULTADOS / "21_escenarios_red.xlsx", nombre: str = "fig_escenarios_red") -> None:
    x = pd.ExcelFile(ruta)
    precios = x.parse("precios")
    res = x.parse("resumen_mercados")
    sens = x.parse("sensibilidad")
    mapa = x.parse("mapa_decision")
    umbral = x.parse("umbral_capex_bess")
    tarifa = float(precios.loc[precios.mercado != "Aislado (VoLL, sin venta)", "compra_usd_mwh"].iloc[0])
    mercados = list(precios.mercado)

    fig, ejes = rejilla(3, 2, alto_ej=1.65, sep_v=0.95, sep_h=1.05, y0=0.75, arriba=0.45)
    (ax_a, ax_b), (ax_c, ax_d), (ax_e, ax_f) = ejes

    # (a) costo neto de la mejor opción
    ancho = 0.2
    for j, (r, color, et) in enumerate(RESTRICCIONES):
        v = res[res.restriccion == r].set_index("mercado").reindex(mercados).costo_usd_mwh
        ax_a.bar(np.arange(len(mercados)) + (j - 1.5) * ancho, v, width=ancho, color=color, label=et)
    ax_a.axhline(tarifa, color="k", ls="--", lw=1.0)
    ax_a.text(len(mercados) - 0.45, tarifa * 0.93, f"tariff {tarifa:.0f}", ha="right", va="top", fontsize=6.5)
    ax_a.set_xticks(range(len(mercados)), [NOMBRE_MERCADO.get(m, m) for m in mercados], fontsize=7)
    formatear_eje(ax_a, xlabel="Market (sale of surplus)", ylabel="Net cost (USD/MWh demand)",
                  menores_x=NullLocator())
    ax_a.tick_params(axis="x", which="both", top=False)
    ax_a.set_ylim(0, res.costo_usd_mwh.max() * 1.45)
    ax_a.legend(fontsize=6.3, ncol=2, loc="upper left", frameon=False, handlelength=1.0, columnspacing=0.8)
    etiqueta_panel(ax_a, "(a)", debajo=0.62)

    # (b) configuración de la mejor opción libre
    libre = res[res.restriccion == "libre"].set_index("mercado").reindex(mercados)
    base = np.zeros(len(mercados))
    for conf, color in COLOR_CONF.items():
        v = libre[conf].to_numpy(float)
        ax_b.bar(range(len(mercados)), v, bottom=base, color=color, width=0.65, label=NOMBRE_CONF[conf])
        base += v
    ax_b.set_xticks(range(len(mercados)), [NOMBRE_MERCADO.get(m, m) for m in mercados], fontsize=7)
    formatear_eje(ax_b, xlabel="Market (sale of surplus)", ylabel="Sites (no target)", menores_x=NullLocator())
    ax_b.tick_params(axis="x", which="both", top=False)
    ax_b.legend(fontsize=6.5, loc="upper left", frameon=False)
    ax_b.set_ylim(0, base.max() * 1.45)
    etiqueta_panel(ax_b, "(b)", debajo=0.62)

    # (c) mapa de decisión
    tabla = mapa.pivot(index="compra_cop_kwh", columns="venta_cop_kwh", values="ahorro_vs_red") * 100
    im = ax_c.imshow(tabla.to_numpy(), origin="lower", aspect="auto", cmap="YlGnBu", vmin=0)
    for i in range(tabla.shape[0]):
        for j in range(tabla.shape[1]):
            v = tabla.iat[i, j]
            ax_c.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=6,
                      color="white" if v > 0.6 * np.nanmax(tabla.to_numpy()) else "k")
    ax_c.set_xticks(range(tabla.shape[1]), [f"{v:.0f}" for v in tabla.columns], fontsize=7)
    ax_c.set_yticks(range(tabla.shape[0]), [f"{v:.0f}" for v in tabla.index], fontsize=7)
    tar_cop = CFG.economia.precio_red_cop_kwh
    bolsa = CFG.crudo["escenarios_red"]["precio_bolsa_cop_kwh"]
    if tar_cop in tabla.index and bolsa in tabla.columns:
        i, j = list(tabla.index).index(tar_cop), list(tabla.columns).index(bolsa)
        ax_c.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, ec="k", lw=1.4))
    ax_c.set_xlabel("Sale price (COP/kWh)")
    ax_c.set_ylabel("Purchase price (COP/kWh)")
    ax_c.tick_params(which="both", direction="in", top=False, right=False)
    barra_color(fig, ax_c, im, "Saving (%)")
    etiqueta_panel(ax_c, "(c)", debajo=0.50)

    # (d) y (e) sensibilidad
    for ax, restr, col, ylab, esc in ((ax_d, "libre", "ahorro_vs_red", "Saving vs grid only (%)", 100),
                                      (ax_e, "LPSP ≤ 2 %", "costo_usd_mwh", "Net cost, LPSP ≤ 2% (USD/MWh)", 1)):
        s = sens[sens.restriccion == restr]
        for p, (et, color) in PARAMETROS.items():
            g = s[s.parametro == p].sort_values("factor")
            ax.plot(g.factor, g[col] * esc, "-o", ms=2.5, color=color, label=et, lw=1.3)
        ax.axvline(1.0, color="k", lw=0.6, ls=":")
        formatear_eje(ax, xlabel="Factor on base value", ylabel=ylab)
    ax_d.legend(fontsize=6.5, frameon=False, loc="upper left")
    etiqueta_panel(ax_d, "(d)", debajo=0.50)
    etiqueta_panel(ax_e, "(e)", debajo=0.50)

    # (f) umbral del CAPEX de la batería
    u = umbral.sort_values("factor_capex_bess")
    ax_f.bar(u.factor_capex_bess, u["FV + BESS + red"], width=0.06, color=AZUL, label="PV + BESS + grid")
    ax_f.set_xlim(1.05, 0.05)
    formatear_eje(ax_f, xlabel="BESS cost (fraction of base)", ylabel="Sites with BESS (no target)")
    ax_f.set_ylim(0, max(1, int(libre.n_sitios.max())))
    ax_f.yaxis.set_major_locator(MaxNLocator(integer=True))
    etiqueta_panel(ax_f, "(f)", debajo=0.50)

    guardar(fig, "capitulo_4", nombre)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "fig_escenarios_red_sintetico")
    else:
        main()
