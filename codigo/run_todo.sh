#!/usr/bin/env bash
# Corre el análisis de la tesis de punta a punta y regenera las figuras.
#
# Uso (desde la carpeta codigo/):
#   ./run_todo.sh           # todo, incluidas las series barajadas (~1 h)
#   ./run_todo.sh rapido    # sin el paso 14 (series barajadas y verificación)
#
# Requiere el entorno instalado (ver README.md). Todos los parámetros están
# en config.yaml; los resultados quedan en resultados/articulo2/ y las
# figuras en ../figuras/.
set -euo pipefail
cd "$(dirname "$0")"

PY="${PY:-./.venv/bin/python}"
[ -x "$PY" ] || PY=python3
export PYTHONPATH="src${PYTHONPATH:+:$PYTHONPATH}"

paso () { echo; echo "=== $1 ($(date +%H:%M:%S)) ==="; "$PY" "pipeline/$1.py"; }

"$PY" -m pytest tests/ -q

paso 10_resultados_articulo2     # curvas, kappa, B y M de los 51 sitios; costos
paso 11_analisis_articulo2       # modelos sustitutos, validación, bootstrap, VIF
paso 12_reglas_articulo2         # reglas de operación y cota de previsión perfecta
if [ "${1:-}" != "rapido" ]; then
  paso 14_series_sinteticas      # verificación de B y M y series barajadas (~1 h)
fi
paso 15_zonas_aplicacion         # cinco zonas no usadas para ajustar
paso 16_robustez_kt_p10          # eventos sobre kt y P10 diario (hito H2)
paso 17_economia_h3              # costos separados, potencia, vida, sensibilidad (hito H3)
paso 18_enso_h4                  # ENSO, zonas fuera de rango, operación por escenario (hito H4)
paso 21_escenarios_red           # comprar y vender a la red: mejor configuración y sensibilidad
paso 13_cifras_articulo2         # todas las cifras del texto
paso 19_cifras_hitos             # cifras de los hitos H2, H3 y H4
paso 20_visor_subestaciones      # visor interactivo de las 51 subestaciones (resultados/visor/)

echo; echo "=== figuras ==="
"$PY" ../figuras/generar_todas.py
echo; echo "Listo."
