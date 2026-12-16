"""Tests de los escenarios de compra y venta con la red.

Donde se puede, el valor esperado es analítico: sin planta todo se compra
a la tarifa; sin batería la energía comprada y la vendida son las sumas de
los déficits y de los excedentes horarios.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from intermitencia.config import Bess, Economia
from intermitencia.economia import HORAS_ANIO, costear, costo_anual_fv_por_mw
from intermitencia.escenarios_red import (CONFIGURACIONES, Mercado, clasificar, costear_rejilla,
                                          mejor_opcion, simular_rejilla)

BESS = Bess(duracion_h=4.0, limitar_potencia=True, eff_carga=0.922, eff_descarga=0.922,
            soc_min_frac=0.10, soc_max_frac=0.90, soc_inicial_frac=0.5, autodescarga_frac_h=0.0)
ECO = Economia(tasa_descuento=0.115, vida_proyecto_anios=25, capex_pv_usd_kw=1560.0,
               capex_bess_energia_usd_kwh=241.0, capex_bess_potencia_usd_kw=372.0,
               opex_pv_usd_kw_anio=22.0, opex_bess_usd_kwh_anio=13.36, vida_bess_anios=15,
               ciclos_vida=5475, voll_usd_mwh=546.3, costo_vertimiento_usd_mwh=0.0,
               base_potencia_pv="dc", relacion_dc_ac_pv=1.34)
D, PR = 20.0, 0.8
RED = Mercado("red", precio_compra_usd_mwh=120.0, precio_venta_usd_mwh=54.0)


def _ghi(n_dias=365 * 2, semilla=3):
    """GHI horaria sintética: perfil senoidal y claridad diaria aleatoria."""
    rng = np.random.default_rng(semilla)
    h = np.arange(24)
    cielo = np.clip(np.sin(np.pi * (h + 0.5 - 6.0) / 12.0), 0.0, None) * 1000.0
    kt = np.clip(rng.normal(0.65, 0.15, n_dias), 0.05, 1.0)
    return (kt[:, None] * cielo[None, :]).ravel()


def test_costo_anual_fv_igual_a_costear():
    c = costear(50.0, 0.0, 0.0, 0.0, 0.0, 0.0, D * HORAS_ANIO, ECO)
    assert costo_anual_fv_por_mw(ECO) * 50.0 == pytest.approx(c.anual_capex_usd + c.anual_opex_usd)


def test_rejilla_sin_bateria_es_analitica():
    ghi = _ghi()
    rej = simular_rejilla(ghi, [0.0, 40.0], [0.0], BESS, D, PR)
    anios = ghi.size / HORAS_ANIO
    sin_planta = rej[rej.p_pv_mw == 0].iloc[0]
    assert sin_planta.lpsp == pytest.approx(1.0)
    assert sin_planta.ens_mwh_anio == pytest.approx(D * HORAS_ANIO)
    assert sin_planta.vertimiento_mwh_anio == pytest.approx(0.0)
    bal = ghi * 40.0 * PR / 1000.0 - D
    fila = rej[rej.p_pv_mw == 40.0].iloc[0]
    assert fila.ens_mwh_anio == pytest.approx(-bal[bal < 0].sum() / anios)
    assert fila.vertimiento_mwh_anio == pytest.approx(bal[bal > 0].sum() / anios)


def test_solo_red_cuesta_la_tarifa():
    rej = simular_rejilla(_ghi(), [0.0], [0.0], BESS, D, PR)
    c = costear_rejilla(rej, ECO, RED, D, 4.0).iloc[0]
    assert c.costo_usd_mwh == pytest.approx(RED.precio_compra_usd_mwh)
    assert c.ahorro_vs_red == pytest.approx(0.0)


def test_venta_baja_el_costo_neto():
    rej = simular_rejilla(_ghi(), [60.0], [0.0], BESS, D, PR)
    sin = costear_rejilla(rej, ECO, replace(RED, precio_venta_usd_mwh=0.0), D, 4.0).iloc[0]
    con = costear_rejilla(rej, ECO, RED, D, 4.0).iloc[0]
    esperado = RED.precio_venta_usd_mwh * rej.vertimiento_mwh_anio.iloc[0] / (D * HORAS_ANIO)
    assert sin.costo_usd_mwh - con.costo_usd_mwh == pytest.approx(esperado)


def test_metas_cumplidas_y_mejor_opcion_las_respeta():
    rej = simular_rejilla(_ghi(), [0.0, 60.0, 120.0], [0.0, 40.0], BESS, D, PR, metas_lpsp=(0.05,))
    metas = rej[rej.origen == "meta_0.05"]
    assert len(metas) >= 1 and (metas.lpsp <= 0.05 + 1e-3).all()
    c = costear_rejilla(rej, ECO, RED, D, 4.0)
    libre = mejor_opcion(c)
    firme = mejor_opcion(c, meta_lpsp=0.05)
    assert firme.lpsp <= 0.05 + 1e-4
    assert libre.costo_usd_mwh <= firme.costo_usd_mwh + 1e-9      # la restricción no abarata
    assert mejor_opcion(c[c.lpsp > 0.5], meta_lpsp=0.01).empty


def test_red_barata_gana_solo_red():
    """Si la tarifa es menor que el costo de la energía FV, conviene no instalar nada."""
    rej = simular_rejilla(_ghi(), [0.0, 20.0, 60.0], [0.0, 40.0], BESS, D, PR)
    barata = Mercado("barata", precio_compra_usd_mwh=10.0, precio_venta_usd_mwh=0.0)
    assert mejor_opcion(costear_rejilla(rej, ECO, barata, D, 4.0)).configuracion == "Solo red"


def test_clasificar():
    assert clasificar(0.0, 0.0) == CONFIGURACIONES[0]
    assert clasificar(10.0, 0.0) == CONFIGURACIONES[1]
    assert clasificar(10.0, 5.0) == CONFIGURACIONES[2]
    assert list(clasificar(np.array([0.0, 1.0, 1.0]), np.array([0.0, 0.0, 1.0]))) == list(CONFIGURACIONES)


def test_analizar_con_config_sintetica():
    """El análisis completo corre y es coherente en dos sitios sintéticos."""
    er = {"metas_lpsp": [0.05], "precio_bolsa_cop_kwh": 187.35, "precio_subasta_cop_kwh": 315.87,
          "mercados": [{"nombre": "sin venta", "compra": "tarifa", "venta": 0},
                       {"nombre": "bolsa", "compra": "tarifa", "venta": "bolsa"}],
          "mercado_base": "bolsa", "factores_sensibilidad": [0.7, 1.0, 1.3],
          "mapa_precios_compra_cop_kwh": [100.0, 414.0], "mapa_precios_venta_cop_kwh": [0.0, 187.35],
          "factores_capex_bess": [1.0, 0.1]}
    eco = replace(ECO, valor_ens="red", precio_red_cop_kwh=414.0, trm_cop_usd=3443.59)
    partes = []
    for i in range(2):
        r = simular_rejilla(_ghi(semilla=i), [0.0, 20.0, 60.0, 120.0], [0.0, 40.0, 200.0], BESS, D, PR, (0.05,))
        r.insert(0, "Serie", f"s{i}")
        partes.append(r)
    t = __import__("intermitencia.escenarios_red", fromlist=["analizar"]).analizar(
        pd.concat(partes, ignore_index=True), eco, er, D, 4.0)
    res = t["resumen_mercados"]
    assert set(res.mercado) == {"sin venta", "bolsa"}
    libre = res[res.restriccion == "libre"].set_index("mercado")
    # Vender el excedente nunca encarece la mejor opción.
    assert libre.loc["bolsa", "costo_usd_mwh"] <= libre.loc["sin venta", "costo_usd_mwh"] + 1e-9
    # Con la compra a 100 COP/kWh (29 USD/MWh) lo mejor es solo red.
    mapa = t["mapa_decision"]
    assert (mapa[mapa.compra_cop_kwh == 100.0]["Solo red"] == 2).all()
    # La sensibilidad del costo al precio de compra es creciente.
    s = t["sensibilidad"]
    c = s[(s.parametro == "Precio de compra") & (s.restriccion == "libre")].sort_values("factor").costo_usd_mwh
    assert c.is_monotonic_increasing
