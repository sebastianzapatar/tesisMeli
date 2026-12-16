![Metodología de la tesis](datos/Figure.png)
![Ejemplo](datos/Ejemplo.png)

# Modelo de intermitencia — dimensionamiento PV + BESS

Dimensionamiento de plantas solares con almacenamiento a partir de métricas
de intermitencia (burstiness *B* y memory *M*) de las series de irradiancia,
con criterio económico.

> **Para retomar el trabajo desde otro computador, lee
> [`revision/BITACORA.md`](revision/BITACORA.md)**: contiene el estado, las decisiones, los
> hallazgos y los comandos de instalación.

---

## Instalación

Todos los comandos se corren desde la carpeta `codigo/`.

```bash
cd codigo
python3.12 -m venv .venv
./.venv/bin/python -m pip install -e ".[dev,rapido,notebook]"
./.venv/bin/python -m pytest tests/ -q      # 109 tests
```

Python 3.11–3.12. `numba` es opcional: sin él todo funciona, pero la
simulación es ~100× más lenta.

## Cómo correr

Desde `codigo/`:

```bash
./run_todo.sh            # tests, todos los pasos y todas las figuras (~1 h 15 min)
./run_todo.sh rapido     # igual, sin el paso 14 de series barajadas (~15 min)
```

O paso a paso (con `PYTHONPATH=src`):

```bash
python pipeline/10_resultados_articulo2.py   # curvas, kappa, B y M de los 51 sitios; costos
python pipeline/11_analisis_articulo2.py     # modelos sustitutos, validación, bootstrap, VIF
python pipeline/12_reglas_articulo2.py       # reglas de operación y cota de previsión perfecta
python pipeline/14_series_sinteticas.py      # verificación de B y M y series barajadas (~1 h)
python pipeline/15_zonas_aplicacion.py       # cinco zonas no usadas para ajustar
python pipeline/16_robustez_kt_p10.py        # eventos sobre kt y P10 diario (hito H2)
python pipeline/17_economia_h3.py            # costos separados, potencia, vida, sensibilidad (hito H3)
python pipeline/18_enso_h4.py                # ENSO, zonas fuera de rango, operación por escenario (hito H4)
python pipeline/21_escenarios_red.py         # comprar y vender a la red: mejor configuración y sensibilidad
python pipeline/13_cifras_articulo2.py       # todas las cifras del texto
python pipeline/19_cifras_hitos.py           # cifras de los hitos H2, H3 y H4
python pipeline/20_visor_subestaciones.py    # visor interactivo de las 51 subestaciones
python ../figuras/generar_todas.py           # todas las figuras de la tesis
```

Los pasos 01 a 09 de `codigo/pipeline/` son de la versión de agosto de 2026: se
conservan para comparar, pero `run_todo.sh` no los corre y no producen resultados de
la tesis.

Todos los parámetros están en [`codigo/config.yaml`](codigo/config.yaml). **No hay
números mágicos en el código**: para cambiar un supuesto se edita ese
archivo y se vuelve a correr.

## Qué hace cada paso

| Paso | Qué responde | Salidas en `resultados/articulo2/` |
|---|---|---|
| `10_resultados_articulo2` | Curvas capacidad–confiabilidad, κ, B y M diarias y horarias, capacidad para cada meta, costos a planta común y de mínimo costo, sensibilidad de B y M a la planta | `10_*` |
| `11_analisis_articulo2` | ¿B y M aportan sobre la PSH? Modelos anidados, LOO, bloques, bootstrap, VIF, robustez a la ventana de ajuste | `11_*` |
| `12_reglas_articulo2` | Despacho directo, reserva de SOC y ventana de la tarde; cota de programación lineal | `12_*` |
| `13_cifras_articulo2` | Imprime y guarda cada cifra citada en el texto | `13_cifras.json` |
| `14_series_sinteticas` | Verificación de los estimadores y series con los días barajados | `14_*` |
| `15_zonas_aplicacion` | Modelo aplicado a cinco zonas nuevas | `15_*` |
| `16_robustez_kt_p10` | B y M con eventos sobre kt; P10 diario como competidor | `16_robustez_kt_p10.xlsx` |
| `17_economia_h3` | Costos separados, duración E/P, vida útil, degradación, valor del vertimiento, ley estirada, sensibilidad ±30 % | `17_economia_h3.xlsx` |
| `18_enso_h4` | Intermitencia y LPSP por fase ENSO (Kruskal-Wallis, ε²), zonas frente al rango de entrenamiento, reglas y cota por fase y tercil de B | `18_enso_h4.xlsx` |
| `21_escenarios_red` | Con el sistema conectado, ¿conviene solo red, FV + red o FV + BESS + red? Cinco mercados (aislado, sin venta, venta a bolsa, a precio de subasta, medición neta), libre y con metas de firmeza; sensibilidad de 0,5 a 1,5 veces en compra, venta, CAPEX FV, CAPEX batería y tasa; mapa de decisión compra × venta; CAPEX con el que entra la batería | `21_escenarios_red.xlsx`, `21_rejilla.csv.gz` |
| `19_cifras_hitos` | Cifras de los pasos 16 a 18 que cita el texto | `19_cifras_hitos.json` |
| `20_visor_subestaciones` | Mapa interactivo de las 51 subestaciones con sus resultados (coordenadas aproximadas, solo para dibujar) | `resultados/visor/` |

## Figuras de la tesis

Las figuras están en [`figuras/`](figuras/README.md): una carpeta por capítulo,
con **cada figura junto al script que la hace**. Las del capítulo 4 leen las
tablas de `codigo/resultados/articulo2/` sin volver a simular. Los diagramas
conceptuales se hacen aparte, en Canva. Para regenerarlas, desde la raíz:

```bash
python figuras/generar_todas.py
```

## Resultados principales

> Las cifras de costos de esta sección son de antes del 16-dic-2026 (CAPEX FV en base AC y
> energía no servida al VoLL); ver [Fuentes de los costos](#fuentes-de-los-costos).

Batería operada entre 10 % y 90 % de su capacidad, planta común de 7,5 veces la
demanda, almacenamiento en horas de demanda (valores nominales).

- **Dos regímenes.** Hasta unas 17 h de demanda la batería cubre la noche; después
  la LPSP decae de forma exponencial con una constante κ propia de cada sitio
  (mediana 14,2 h; de 4,4 a 336 h).
- **El recurso explica la mayor parte.** La PSH explica el 79 % de ln κ fuera de muestra.
- **La burstiness diaria aporta.** Con B el R² fuera de muestra sube a 0,888 y cumple
  los cuatro criterios fijados de antemano; la memoria M aporta poco una vez se conoce B,
  pero se conserva. El modelo adoptado tiene los tres parámetros:

  ```
  ln κ = 19,32 − 3,03·PSH + 4,08·B + 0,95·M       (κ en horas de demanda)
  ```

  M se conserva porque el par (B, M) describe la secuencia completa de eventos (Goh y
  Barabási, 2008), porque en otros climas la memoria puede pesar más y porque casi no
  cuesta precisión (R² LOO 0,886 frente a 0,888; 0,29 frente a 0,28 en las zonas nuevas).

- **El orden de los días importa.** Con los mismos días al azar, la batería para 1 %
  baja en los 51 sitios (mediana 14 %, hasta 92 %).
- **Costos.** Cada punto de LPSP cuesta 126 kUSD/año (de 5 % a 2 %) y 502 kUSD/año
  (de 2 % a 1 %) por MW firme con solo batería; agrandar la planta es más barato.
- **Operación.** El despacho directo es óptimo para minimizar la energía no servida, en
  todas las fases ENSO y terciles de B.
- **Robustez.** Con eventos sobre kt, B sigue aportando (+0,063 en R² LOO); ±30 % en los
  costos mueve la planta óptima 0,5D como máximo; 4 h está a menos de 1,3 % de la duración
  óptima; la degradación al 80 % exige 25 % más batería.
- **ENSO.** Los años La Niña tienen menos PSH y más días de déficit; la batería de 2 % se
  pasa de la meta en el 57 % de esos sitio-años y el peor año es La Niña en 40 de 51 sitios.

Los datos se describen en [`datos/DATOS.md`](datos/DATOS.md) (con hashes SHA-256). Para
citar el código, ver [`CITATION.cff`](CITATION.cff).

Detalle completo en el capítulo 4 de la tesis y en el artículo 2.

## Estructura

```
Entrega 1 … Entrega 6/       material de cada entrega de la tesis
articulos/                   artículos publicados (revisión sistemática)
figuras/                     figuras de los capítulos 1 a 4 y el código que las hace
codigo/
  config.yaml                todos los parámetros
  src/intermitencia/         el paquete
  pipeline/                  scripts numerados
  tests/                     pytest
  visor/                     plantilla y datos del visor de subestaciones (paso 20)
  experimentos/              experimentos que no requieren datos
  legacy/                    los 7 scripts originales, sin modificar
  resultados/                salidas; resultados/articulo2/ tiene las tablas del capítulo 4
datos/
  51 series/                 series de GHI (los Excel no se versionan)
  DATOS.md                   procedencia, control de calidad y cómo obtener los datos
revision/
  REVISION_TESIS.md          revisión de la tesis
  BITACORA.md                estado, decisiones y hallazgos
  docs/                      fuentes de costos y documentos de apoyo
```

Los datos crudos están en `datos/51 series/`; `codigo/config.yaml` apunta a
ellos. Los Excel están excluidos de Git: consulta [`datos/DATOS.md`](datos/DATOS.md)
para saber cuáles son realmente necesarios y cómo compartirlos sin inflar el
repositorio.

## Escenarios de compra y venta con la red (paso 21)

La red cubre lo que el sistema no sirve (se compra a la tarifa) y puede recibir el
excedente (se vende). Para cada sitio se busca la configuración de menor costo neto por
MWh de demanda; «solo red» cuesta exactamente la tarifa, así que todo se compara con ella.
Precios de venta: bolsa (187 COP/kWh, promedio del 1er trimestre de 2026), subasta 2026
(316 COP/kWh) y medición neta (la tarifa). Todo se configura en `escenarios_red` de
`codigo/config.yaml`; la figura es la 4.11.

Mientras no se corra con los datos, hay una demostración con 12 sitios **sintéticos**
(`codigo/experimentos/escenarios_red_sintetico.py`, salida en
`codigo/resultados/experimentos/`). En ellos, con la tarifa de 414 COP/kWh: lo mejor es FV
sin batería (1,5–2D) en 8 de 12 sitios y solo red en los 4 de menos sol, con un ahorro de
apenas 2 %; el precio de venta casi no cambia el óptimo libre (salvo la medición neta); la
batería solo entra si su CAPEX y su O&M bajan al 10 % del actual; y las metas de firmeza
cuestan de 1,7 (medición neta) a 3,1 veces la tarifa, aunque vender el excedente las abarata mucho.


> **Cambio del 16 de diciembre de 2026.** El CAPEX y el O&M de la planta FV del ATB están
> en kW AC (planta de referencia con ILR 1,34), pero el modelo de generación usa la potencia
> DC. Ahora `economia.base_potencia_pv: "dc"` divide el costo por 1,34 (1164 USD/kW_dc).
> Las tablas de `codigo/resultados/articulo2/` y las cifras de costos de esta página son de
> la base anterior (`"ac"`) hasta que se vuelva a correr `./run_todo.sh` con los datos.
> Estimación sin volver a simular (`codigo/experimentos/recostear_base_capex_pv.py`): el
> costo total por MWh servido baja 11–15 % (13–15 % en el sistema de mínimo costo) y la planta de mínimo costo sube 0,5D para
> 2 % y 1 %; las métricas B, M y κ y el modelo de ln κ no cambian.
>
> **Valor de la energía no servida (16-dic-2026).** El sistema está conectado a la red: la
> energía que no sirve la cubre la red y se paga a la tarifa completa de un usuario no
> regulado industrial en NT4 (414 COP/kWh = 120 USD/MWh; Superservicios, boletín tarifario
> del 1er trimestre de 2026). Antes se valoraba al VoLL (546 USD/MWh), que es propio de un
> sistema aislado; queda como opción `economia.valor_ens: "voll"`. Con las metas fijas de
> LPSP el sistema de mínimo costo no cambia (el costo de la ENS es el mismo en toda la
> frontera), pero el costo total baja otros 4–22 USD/MWh. Además, en 49 de los 51 sitios el
> costo marginal de la batería supera la tarifa en todo el tramo exponencial (LPSP ≤ 30 %):
> frente a la red, las metas de 5, 2 y 1 % son una exigencia de firmeza, no un óptimo
> económico.

Los costos de `config.yaml` tienen su fuente en el comentario de cada línea:
NREL ATB 2024 (planta FV, pasada de kW AC a kW DC con su ILR de 1,34), Cole, Ramasamy y Turan (2025) (batería), Documento
CREG 901 355 de 2026 (tasa de descuento), boletín tarifario de la Superservicios del 1er
trimestre de 2026 (tarifa de la red que valora la energía no suministrada) y Documento
CREG 901 377 de 2026 (VoLL, como alternativa), con la TRM del 30 de junio de 2026.
