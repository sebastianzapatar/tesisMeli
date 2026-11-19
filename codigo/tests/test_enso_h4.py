"""Tests de las piezas del paso 18 (ENSO, hito H4): año ENSO, tamaño de efecto
de Kruskal-Wallis y lectura del archivo RONI."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("paso18", RAIZ / "pipeline" / "18_enso_h4.py")
import sys
sys.path.insert(0, str(RAIZ / "pipeline"))
paso18 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(paso18)


def test_anio_enso_va_de_julio_a_junio():
    idx = pd.DatetimeIndex(["2015-06-30 23:30", "2015-07-01 00:30", "2016-06-30 12:00"])
    assert list(paso18.anio_enso(idx)) == ["2014-15", "2015-16", "2015-16"]


def test_epsilon2_es_cero_sin_diferencias_y_crece_con_el_efecto():
    rng = np.random.default_rng(0)
    iguales = [rng.normal(0, 1, 200) for _ in range(3)]
    distintos = [rng.normal(m, 1, 200) for m in (0, 1, 2)]
    _, p0, e0 = paso18.kw(iguales)
    _, p1, e1 = paso18.kw(distintos)
    assert e0 < 0.02 and p0 > 0.01
    assert e1 > 0.3 and p1 < 1e-10


def test_archivo_roni_tiene_las_tres_fases_y_26_anios():
    r = pd.read_csv(RAIZ.parent / "datos" / "enso" / "roni_ersstv6.csv", comment="#").set_index("anio_enso")
    periodo = r.loc["1998-99":"2023-24"]
    assert len(periodo) == 26
    assert periodo.fase.value_counts().to_dict() == {"La Nina": 13, "El Nino": 8, "Neutral": 5}
