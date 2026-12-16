"""Escenarios de compra y venta con la red: ¿cuál es la mejor configuración?

Con el sistema conectado, la demanda D se abastece con la planta FV, la
batería y la red. La red cubre lo que el sistema no sirve (ENS, que se
**compra** a la tarifa) y puede recibir el excedente que antes se vertía
(se **vende** a un precio de venta). El costo neto anual de abastecer la
demanda es

    C = a_FV·P + c_E·E + p_compra·ENS − p_venta·Vertimiento

y se reporta por MWh de demanda, ``C / (D·8760)``. Así la opción «solo red»
(P = 0, E = 0) cuesta exactamente la tarifa y cualquier configuración se
compara directamente con ella.

El flujo tiene dos partes separadas a propósito:

1. ``simular_rejilla`` corre el simulador horario sobre una rejilla de
   planta y batería (y la batería mínima para cada meta de LPSP). Es lo
   único que necesita la GHI y lo único lento.
2. ``costear_rejilla`` y ``mejor_opcion`` vuelven a costear esa rejilla
   para cualquier precio o costo. Son vectoriales, así que la sensibilidad y
   el mapa de decisión salen sin volver a simular.

La batería solo se carga con el excedente FV (no hay arbitraje con la red):
el arbitraje con precios horarios de XM sigue pendiente (tarea C3).
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from .config import Bess, Economia
from .confiabilidad import evaluar
from .dimensionamiento import capacidad_para_lpsp
from .economia import HORAS_ANIO, costo_anual_bess_por_mwh, costo_anual_fv_por_mw

__all__ = [
    "Mercado",
    "simular_rejilla",
    "costear_rejilla",
    "mejor_opcion",
    "clasificar",
    "CONFIGURACIONES",
    "precio_usd_mwh",
    "mercados_de_config",
    "mejores_por_sitio",
    "resumir",
    "analizar",
]

#: Las tres configuraciones posibles, de la más simple a la más compleja.
CONFIGURACIONES = ("Solo red", "FV + red", "FV + BESS + red")


@dataclass(frozen=True)
class Mercado:
    """Precios con los que se compra a la red y se le vende [USD/MWh]."""

    nombre: str
    precio_compra_usd_mwh: float
    precio_venta_usd_mwh: float


def simular_rejilla(
    ghi: np.ndarray,
    potencias_mw: list[float],
    capacidades_mwh: list[float],
    bess: Bess,
    demanda_mw: float,
    performance_ratio: float,
    metas_lpsp: tuple[float, ...] = (),
) -> pd.DataFrame:
    """Simula cada pareja (planta, batería) y devuelve las energías anuales.

    Además de la rejilla, para cada meta de LPSP y cada planta agrega la
    batería mínima que la cumple (bisección, como el paso 10), para que las
    opciones con restricción de firmeza no dependan del paso de la rejilla.

    Columnas: ``p_pv_mw``, ``e_bess_mwh``, ``origen`` ("rejilla" o
    "meta_<x>"), ``lpsp``, ``ens_mwh_anio`` (energía comprada a la red),
    ``vertimiento_mwh_anio`` (energía que se puede vender),
    ``generacion_mwh_anio``, ``descarga_mwh_anio`` y ``ciclos_por_anio``.
    """
    ghi = np.asarray(ghi, dtype=np.float64)
    n_anios = ghi.size / HORAS_ANIO
    filas = []

    def fila(bal, p, e, origen):
        m = evaluar(bal, e, bess, demanda_mw)
        filas.append({
            "p_pv_mw": float(p), "e_bess_mwh": float(e), "origen": origen,
            "lpsp": m.lpsp,
            "ens_mwh_anio": m.ens_mwh / n_anios,
            "vertimiento_mwh_anio": m.vertimiento_mwh / n_anios,
            "generacion_mwh_anio": m.energia_generada_mwh / n_anios,
            "descarga_mwh_anio": m.descarga_mwh / n_anios,
            "ciclos_por_anio": m.ciclos_por_anio,
        })

    for p in potencias_mw:
        bal = ghi * p * performance_ratio / 1000.0 - demanda_mw
        for e in capacidades_mwh:
            fila(bal, p, e, "rejilla")
        if p <= 0:
            continue
        # Sin energía anual suficiente ninguna batería cumple la meta: no se intenta.
        deficit_minimo = max(0.0, 1.0 - (bal + demanda_mw).sum() / (demanda_mw * bal.size))
        for meta in metas_lpsp:
            if deficit_minimo > meta:
                continue
            e = capacidad_para_lpsp(bal, meta, bess, demanda_mw)
            if np.isfinite(e):
                fila(bal, p, e, f"meta_{meta:g}")
    return pd.DataFrame(filas)


def costear_rejilla(
    rejilla: pd.DataFrame,
    eco: Economia,
    mercado: Mercado,
    demanda_mw: float,
    duracion_h: float,
) -> pd.DataFrame:
    """Agrega el costo neto de cada configuración con los precios del mercado.

    Los costos de inversión y O&M son los de ``costear`` (mismo CRF, mismo
    reemplazo de la batería, CAPEX FV en la base de ``eco``), escritos en
    forma vectorial.
    """
    r = rejilla.copy()
    demanda_anual = demanda_mw * HORAS_ANIO
    r["costo_fv_usd"] = costo_anual_fv_por_mw(eco) * r.p_pv_mw
    r["costo_bess_usd"] = costo_anual_bess_por_mwh(eco, duracion_h) * r.e_bess_mwh
    r["compra_usd"] = mercado.precio_compra_usd_mwh * r.ens_mwh_anio
    r["venta_usd"] = mercado.precio_venta_usd_mwh * r.vertimiento_mwh_anio
    r["costo_neto_usd"] = r.costo_fv_usd + r.costo_bess_usd + r.compra_usd - r.venta_usd
    r["costo_usd_mwh"] = r.costo_neto_usd / demanda_anual
    r["ahorro_vs_red"] = 1.0 - r.costo_usd_mwh / mercado.precio_compra_usd_mwh
    r["autoabastecimiento"] = 1.0 - r.lpsp
    return r


def clasificar(p_pv_mw, e_bess_mwh):
    """Nombre de la configuración: solo red, FV + red o FV + BESS + red."""
    p = np.asarray(p_pv_mw, float)
    e = np.asarray(e_bess_mwh, float)
    nombres = np.where(p <= 0, CONFIGURACIONES[0],
                       np.where(e <= 0, CONFIGURACIONES[1], CONFIGURACIONES[2]))
    return nombres if nombres.ndim else str(nombres)


def mejor_opcion(costeada: pd.DataFrame, meta_lpsp: float | None = None,
                 tol: float = 1e-4) -> pd.Series:
    """Configuración de menor costo neto, con o sin una meta de LPSP.

    Con ``meta_lpsp`` solo se consideran las configuraciones que compran a
    la red como máximo esa fracción de la demanda (restricción de firmeza).
    Devuelve una fila vacía si ninguna la cumple.
    """
    c = costeada if meta_lpsp is None else costeada[costeada.lpsp <= meta_lpsp + tol]
    if c.empty:
        return pd.Series(dtype=float)
    fila = c.loc[c.costo_usd_mwh.idxmin()].copy()
    fila["configuracion"] = clasificar(fila.p_pv_mw, fila.e_bess_mwh)
    return fila


# =====================================================================
# ANÁLISIS COMPLETO (lo usan el paso 21 y el experimento sintético)
# =====================================================================

def precio_usd_mwh(valor, eco: Economia, er: dict) -> float:
    """Convierte un precio de la configuración a USD/MWh.

    ``valor`` puede ser "tarifa" (``economia.precio_red_cop_kwh``), "voll"
    (``economia.voll_usd_mwh``), "bolsa" o "subasta" (de ``escenarios_red``)
    o un número en COP/kWh.
    """
    nombres = {"tarifa": eco.precio_red_cop_kwh,
               "bolsa": er.get("precio_bolsa_cop_kwh"),
               "subasta": er.get("precio_subasta_cop_kwh")}
    if isinstance(valor, str):
        if valor == "voll":
            return float(eco.voll_usd_mwh)
        if valor not in nombres or nombres[valor] is None:
            raise ValueError(f"Precio '{valor}' desconocido en escenarios_red.")
        valor = nombres[valor]
    return float(valor) * 1000.0 / eco.trm_cop_usd


def mercados_de_config(eco: Economia, er: dict) -> list[Mercado]:
    """Los mercados (pareja compra–venta) declarados en ``escenarios_red``."""
    return [Mercado(m["nombre"], precio_usd_mwh(m["compra"], eco, er), precio_usd_mwh(m["venta"], eco, er))
            for m in er["mercados"]]


def mejores_por_sitio(costeada: pd.DataFrame, metas: list[float]) -> pd.DataFrame:
    """Mejor opción de cada sitio, libre y con cada meta de LPSP.

    ``costeada`` debe tener la columna ``Serie``. La columna ``restriccion``
    vale "libre" o la meta (por ejemplo "LPSP ≤ 2 %").
    """
    salida = []
    for meta in [None, *metas]:
        c = costeada if meta is None else costeada[costeada.lpsp <= meta + 1e-4]
        if c.empty:
            continue
        m = c.loc[c.groupby("Serie").costo_usd_mwh.idxmin()].copy()
        m["restriccion"] = "libre" if meta is None else f"LPSP ≤ {meta * 100:g} %"
        salida.append(m)
    m = pd.concat(salida, ignore_index=True)
    m["configuracion"] = clasificar(m.p_pv_mw, m.e_bess_mwh)
    # Óptimo en la planta más grande simulada: el verdadero óptimo puede ser mayor.
    m["en_borde"] = m.p_pv_mw >= costeada.p_pv_mw.max() - 1e-9
    return m


def resumir(mejores: pd.DataFrame, demanda_mw: float, claves: list[str]) -> pd.DataFrame:
    """Medianas y número de sitios por configuración para cada grupo."""
    g = mejores.assign(planta_xD=mejores.p_pv_mw / demanda_mw, bateria_h=mejores.e_bess_mwh / demanda_mw)
    med = g.groupby(claves, sort=False)[["planta_xD", "bateria_h", "lpsp", "costo_usd_mwh",
                                         "ahorro_vs_red"]].median()
    med["n_sitios"] = g.groupby(claves, sort=False).size()
    if "en_borde" in g:
        med["n_en_borde"] = g.groupby(claves, sort=False).en_borde.sum()
    cuenta = (g.groupby(claves, sort=False).configuracion.value_counts().unstack(fill_value=0)
              .reindex(columns=list(CONFIGURACIONES), fill_value=0))
    return med.join(cuenta).reset_index()


def _bess_por(eco: Economia, f: float) -> Economia:
    """Batería con su CAPEX (energía y potencia) y su O&M multiplicados por ``f``.

    El O&M escala con el CAPEX porque la fuente lo define como el 4 % del
    costo de capital (Cole, Ramasamy y Turan, 2025).
    """
    return replace(eco, capex_bess_energia_usd_kwh=eco.capex_bess_energia_usd_kwh * f,
                   capex_bess_potencia_usd_kw=eco.capex_bess_potencia_usd_kw * f,
                   opex_bess_usd_kwh_anio=eco.opex_bess_usd_kwh_anio * f)


def analizar(rejilla: pd.DataFrame, eco: Economia, er: dict, demanda_mw: float,
             duracion_h: float) -> dict[str, pd.DataFrame]:
    """Escenarios de mercado, sensibilidad, mapa de decisión y umbral de la batería.

    ``rejilla`` es la salida de ``simular_rejilla`` de todos los sitios, con
    la columna ``Serie``. Devuelve las tablas que guarda el paso 21.
    """
    metas = [float(x) for x in er["metas_lpsp"]]
    mercados = mercados_de_config(eco, er)
    base = next(m for m in mercados if m.nombre == er["mercado_base"])

    def mejores(e2: Economia, m: Mercado, metas_=metas):
        return mejores_por_sitio(costear_rejilla(rejilla, e2, m, demanda_mw, duracion_h), metas_)

    # 1. Escenarios de mercado
    tabla = []
    for m in mercados:
        b = mejores(eco, m)
        b.insert(0, "mercado", m.nombre)
        b["precio_compra_usd_mwh"] = m.precio_compra_usd_mwh
        b["precio_venta_usd_mwh"] = m.precio_venta_usd_mwh
        tabla.append(b)
    por_sitio = pd.concat(tabla, ignore_index=True)
    resumen = resumir(por_sitio, demanda_mw, ["mercado", "restriccion"])

    # 2. Sensibilidad: barrido de un parámetro a la vez sobre el mercado base
    parametros = {
        "Precio de compra": lambda f: (eco, replace(base, precio_compra_usd_mwh=base.precio_compra_usd_mwh * f)),
        "Precio de venta": lambda f: (eco, replace(base, precio_venta_usd_mwh=base.precio_venta_usd_mwh * f)),
        "CAPEX FV": lambda f: (replace(eco, capex_pv_usd_kw=eco.capex_pv_usd_kw * f), base),
        "CAPEX batería": lambda f: (_bess_por(eco, f), base),
        "Tasa de descuento": lambda f: (replace(eco, tasa_descuento=eco.tasa_descuento * f), base),
    }
    barridos = []
    for nombre, caso in parametros.items():
        for f in er["factores_sensibilidad"]:
            e2, m2 = caso(float(f))
            b = mejores(e2, m2)
            b["parametro"], b["factor"] = nombre, float(f)
            barridos.append(b)
    barridos = resumir(pd.concat(barridos, ignore_index=True), demanda_mw,
                       ["parametro", "factor", "restriccion"])

    # 3. Mapa de decisión: precio de compra x precio de venta (sin meta)
    mapa = []
    for pc in er["mapa_precios_compra_cop_kwh"]:
        for pv in er["mapa_precios_venta_cop_kwh"]:
            m2 = Mercado("mapa", precio_usd_mwh(pc, eco, er), precio_usd_mwh(pv, eco, er))
            b = mejores(eco, m2, [])
            b["compra_cop_kwh"], b["venta_cop_kwh"] = float(pc), float(pv)
            mapa.append(b)
    mapa = resumir(pd.concat(mapa, ignore_index=True), demanda_mw, ["compra_cop_kwh", "venta_cop_kwh"])

    # 4. ¿Con qué CAPEX de la batería entra al óptimo libre?
    umbral = []
    for f in er["factores_capex_bess"]:
        b = mejores(_bess_por(eco, float(f)), base, [])
        b["factor_capex_bess"] = float(f)
        umbral.append(b)
    umbral = resumir(pd.concat(umbral, ignore_index=True), demanda_mw, ["factor_capex_bess"])

    precios = pd.DataFrame([{"mercado": m.nombre, "compra_usd_mwh": m.precio_compra_usd_mwh,
                             "venta_usd_mwh": m.precio_venta_usd_mwh, "base": m.nombre == base.nombre}
                            for m in mercados])
    return {"precios": precios, "resumen_mercados": resumen, "mejor_por_sitio": por_sitio,
            "sensibilidad": barridos, "mapa_decision": mapa, "umbral_capex_bess": umbral}
