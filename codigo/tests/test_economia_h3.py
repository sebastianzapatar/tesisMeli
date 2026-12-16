"""Tests de la economía y el dimensionamiento del hito H3 (paso 17).

Cubren el desglose de costos de ``costear``, el reemplazo de la batería,
el valor del vertimiento, el efecto de la duración E/P y de la
degradación sobre la capacidad necesaria. Donde se puede, el valor
esperado es analítico.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from intermitencia.config import Bess, Economia
from intermitencia.confiabilidad import evaluar
from intermitencia.dimensionamiento import capacidad_para_lpsp
from intermitencia.economia import HORAS_ANIO, _factor_reemplazos, costear, crf

BESS = Bess(duracion_h=4.0, limitar_potencia=True, eff_carga=0.922, eff_descarga=0.922,
            soc_min_frac=0.10, soc_max_frac=0.90, soc_inicial_frac=0.5, autodescarga_frac_h=0.0)
ECO = Economia(tasa_descuento=0.115, vida_proyecto_anios=25, capex_pv_usd_kw=1560.0,
               capex_bess_energia_usd_kwh=241.0, capex_bess_potencia_usd_kw=372.0,
               opex_pv_usd_kw_anio=22.0, opex_bess_usd_kwh_anio=13.36, vida_bess_anios=15,
               ciclos_vida=5475, voll_usd_mwh=546.3, costo_vertimiento_usd_mwh=0.0)


def _balance(n_dias=730, persistencia=0.8, p_mw=150.0, semilla=1):
    rng = np.random.default_rng(semilla)
    est = np.zeros(n_dias, int)
    for j in range(1, n_dias):
        est[j] = est[j - 1] if rng.random() < persistencia else 1 - est[j - 1]
    kt = np.where(est == 0, 0.75, 0.35)
    h = np.arange(24)
    perfil = np.clip(np.sin(np.pi * (h - 6) / 12), 0, None) * 1000.0
    ghi = (kt[:, None] * perfil[None, :]).ravel()
    return ghi * p_mw * 0.8 / 1000.0 - 20.0


def test_factor_reemplazos_un_reemplazo_en_25_anios():
    assert _factor_reemplazos(15, 25, 0.115) == pytest.approx(1 + 1 / 1.115 ** 15)
    assert _factor_reemplazos(30, 25, 0.115) == pytest.approx(1.0)


def test_costear_suma_componentes_y_lcoe():
    c = costear(150.0, 400.0, 100.0, 1752.0, 0.0, 1000.0, 20 * HORAS_ANIO,
                replace(ECO, costo_vertimiento_usd_mwh=10.0))
    f = crf(0.115, 25)
    capex_pv = 1560e3 * 150
    capex_bess = _factor_reemplazos(15, 25, 0.115) * (241e3 * 400 + 372e3 * 100)
    assert c.anual_capex_usd == pytest.approx((capex_pv + capex_bess) * f)
    assert c.anual_opex_usd == pytest.approx(22e3 * 150 + 13.36e3 * 400)
    assert c.anual_ens_usd == pytest.approx(546.3 * 1752.0)
    assert c.anual_vertimiento_usd == pytest.approx(10.0 * 1000.0)
    total = c.anual_capex_usd + c.anual_opex_usd + c.anual_ens_usd + c.anual_vertimiento_usd
    assert c.anual_total_usd == pytest.approx(total)
    assert c.lcoe_usd_mwh == pytest.approx(total / (20 * HORAS_ANIO - 1752.0))


def test_vender_el_vertimiento_reduce_el_costo():
    base = costear(150.0, 400.0, 100.0, 0.0, 0.0, 5000.0, 20 * HORAS_ANIO, ECO)
    venta = costear(150.0, 400.0, 100.0, 0.0, 0.0, 5000.0, 20 * HORAS_ANIO,
                    replace(ECO, costo_vertimiento_usd_mwh=-92.0))
    assert base.anual_total_usd - venta.anual_total_usd == pytest.approx(92.0 * 5000.0)


def test_menos_capacidad_por_degradacion_sube_la_lpsp():
    bal = _balance()
    e = capacidad_para_lpsp(bal, 0.05, BESS, 20.0)
    lp = [evaluar(bal, e * k, BESS, 20.0).lpsp for k in (1.0, 0.9, 0.8)]
    assert lp[0] == pytest.approx(0.05, abs=1e-3)
    assert lp[0] < lp[1] < lp[2]


def test_duracion_larga_limita_la_carga_y_exige_mas_energia():
    bal = _balance(semilla=5, p_mw=180.0)
    e4 = capacidad_para_lpsp(bal, 0.05, BESS, 20.0)
    e20 = capacidad_para_lpsp(bal, 0.05, replace(BESS, duracion_h=20.0), 20.0)
    assert e20 >= e4 - 1e-6


def test_supuestos_h3_en_config():
    """Los supuestos del paso 17 viven en config.yaml (sección economia_h3).

    Comprueba que están, que son coherentes y que la duración de referencia
    de la batería está entre las probadas (el paso 17 la usa como base del
    costo relativo).
    """
    from intermitencia.config import Config

    cfg = Config.cargar()
    h3 = cfg.crudo["economia_h3"]
    assert cfg.bess.duracion_h in [float(d) for d in h3["duraciones_h"]]
    fin = float(h3["capacidad_fin_vida_frac"])
    assert 0.0 < fin < 1.0
    assert 0.0 in [float(x) for x in h3["precios_vertimiento_usd_mwh"]]   # caso base sin venta
    assert 0.0 < float(h3["variacion_sensibilidad"]) < 1.0


def test_capex_pv_base_dc():
    """Con base "dc" el costo por kW AC citado se divide por el ILR; "ac" es lo anterior."""
    p_mw, f = 150.0, crf(ECO.tasa_descuento, ECO.vida_proyecto_anios)
    ac = costear(p_mw, 0.0, 0.0, 0.0, 0.0, 0.0, 20 * HORAS_ANIO, ECO)
    dc = costear(p_mw, 0.0, 0.0, 0.0, 0.0, 0.0, 20 * HORAS_ANIO,
                 replace(ECO, base_potencia_pv="dc", relacion_dc_ac_pv=1.34))
    assert ac.capex_pv_usd == pytest.approx(1560e3 * p_mw)
    assert dc.capex_pv_usd == pytest.approx(1560e3 / 1.34 * p_mw)
    assert dc.anual_total_usd == pytest.approx((1560e3 * f + 22e3) / 1.34 * p_mw)
    # Con ILR = 1 las dos bases coinciden.
    uno = costear(p_mw, 0.0, 0.0, 0.0, 0.0, 0.0, 20 * HORAS_ANIO,
                  replace(ECO, base_potencia_pv="dc", relacion_dc_ac_pv=1.0))
    assert uno.anual_total_usd == pytest.approx(ac.anual_total_usd)


def test_config_usa_base_dc():
    from intermitencia.config import Config

    eco = Config.cargar().economia
    assert eco.base_potencia_pv == "dc"
    assert eco.capex_pv_usd_kw_modelo == pytest.approx(eco.capex_pv_usd_kw / eco.relacion_dc_ac_pv)


def test_valor_ens_red_y_voll():
    """La ENS se valora a la tarifa de la red (COP/kWh / TRM) o al VoLL."""
    red = replace(ECO, valor_ens="red", precio_red_cop_kwh=414.0, trm_cop_usd=3443.59)
    assert red.costo_ens_usd_mwh == pytest.approx(414.0 * 1000 / 3443.59)
    assert ECO.costo_ens_usd_mwh == pytest.approx(546.3)          # por defecto: VoLL
    ens = 1000.0                                                   # MWh/año
    a = costear(150.0, 0.0, 0.0, ens, 0.0, 0.0, 20 * HORAS_ANIO, ECO)
    b = costear(150.0, 0.0, 0.0, ens, 0.0, 0.0, 20 * HORAS_ANIO, red)
    assert a.anual_ens_usd == pytest.approx(546.3 * ens)
    assert b.anual_ens_usd == pytest.approx(414.0 * 1000 / 3443.59 * ens)
    # Solo cambia el término de la ENS.
    assert a.anual_total_usd - b.anual_total_usd == pytest.approx(a.anual_ens_usd - b.anual_ens_usd)


def test_config_valor_ens_red():
    from intermitencia.config import Config

    eco = Config.cargar().economia
    assert eco.valor_ens == "red"
    assert 50.0 < eco.costo_ens_usd_mwh < eco.voll_usd_mwh
