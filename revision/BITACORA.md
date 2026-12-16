# Bitácora del proyecto — Modelo de intermitencia PV + BESS

> Documento de traspaso. **Actualizar al final de cada sesión.**

## Estado al 15 de diciembre de 2026 (revisión del director antes del hito H3)

- **Al día frente al plan.** T08–T12 (hito H3, 18 dic) están hechas y van más adelantadas
  que el plan: T13–T15 (hito H4, 29 ene) ya están calculadas y en el capítulo 4. Lo que
  falta de H3 es de T16: referencias de los capítulos 2 y 3 contra su DOI, comentarios de la
  coorientación y los PDF de las figuras de los capítulos 3 y 4 en el repositorio. Lo que
  está atrasado es de T02 (licencia y depósito de los datos).
- **Verificado sin los datos crudos:** 97 tests pasan; todas las figuras que leen las tablas
  de `resultados/articulo2/` se regeneran sin error; las cifras de la Entrega 3 revisadas
  (T08, T10, coeficientes del modelo, κ) coinciden con `13_cifras.json`,
  `19_cifras_hitos.json` y `10_sitios.xlsx`. Los pasos 10–19 no se volvieron a correr porque
  los Excel no están en este computador.
- **Decisiones:** los puntos 1 (CAPEX FV) y 2 (valor de la ENS) de §6 quedaron resueltos en
  el código el 16-dic-2026; falta volver a correr el pipeline con los datos.

## Estado al 18 de noviembre de 2026 (hitos H4 a H6)

- **Pipeline:** pasos 10 a 19; `run_todo.sh` corre los 96 tests, los pasos y las figuras.
- **Hito H4 (paso 18):** ENSO con el RONI de la NOAA (`datos/enso/roni_ersstv6.csv`; 26 años:
  8 El Niño, 5 neutrales, 13 La Niña). La Niña: −0,04 h/día de PSH, +6,5 días de déficit, la
  batería de 2 % se pasa de la meta en el 57 % de los sitio-años; peor año La Niña en 40 de 51
  sitios. Efectos pequeños (ε² 0,03–0,12). Ninguna zona fuera del rango (palanca máxima 0,146 <
  0,157 en el modelo adoptado). R1 óptima en todas las fases y terciles de B. Figura 4.10 (`fig_4_10_enso.py`).
- **Hito H5:** tesis (137 p.) y artículo 2 (44 p.) actualizados con robustez, economía H3, ENSO y
  la frase de alcance (energía, no potencia para rampas).
- **Hito H6:** `datos/DATOS.md`, `CITATION.cff` y `.zenodo.json` agregados; 32 DOI nuevos en la
  bibliografía (53 de 136 entradas). Pendientes de la autora: comentarios del director y la
  coorientación, licencia, etiqueta v1.0.0 y DOI de Zenodo, envío del artículo 2, revisión contra
  la guía de formato de la EIA, diagramas en Canva.

## Estado al 17 de noviembre de 2026 (hito H3)

- **Configuración final:** batería con estado de carga entre 10 % y 90 % (80 % utilizable),
  E/P = 4 h, eficiencia ida y vuelta 0,85, planta común de 7,5D (150 MW), demanda plana de
  20 MW, metas de LPSP de 5, 2 y 1 %. Costos con fuente en `codigo/config.yaml`.
- **Pipeline vigente:** pasos 10 a 17 en `codigo/pipeline/`; `codigo/run_todo.sh` los corre en
  orden junto con los tests (93) y las figuras. Los pasos 01–09 de la versión de agosto siguen
  en `codigo/pipeline/`, pero `run_todo.sh` no los corre; las secciones de abajo los mencionan
  solo como historia.
- **Hito H2 (métrica):** B diaria aporta sobre la PSH (R² LOO de 0,793 a 0,888; cumple los
  criterios fijados de antemano); M aporta poco una vez se conoce B, pero se conserva: el modelo
  adoptado es PSH + B + M (decisión de la autora, 18 nov 2026). Pruebas de robustez con
  eventos sobre kt y con el P10 diario en el paso 16.
- **Hito H3 (economía y dimensionamiento, paso 17):**
  - T08: costos separados por MWh servido (planta, batería, VoLL·ENS).
  - T09: duración E/P de 4 a 20 h (la de 8 h es ~1 % más barata; más de 8 h encarece), vida
    útil = mín(15 años, ciclos) → manda la vida calendario (21–28 años por ciclos), degradación
    lineal al 80 % (la LPSP media en la vida casi se duplica; dimensionar al fin de vida cuesta
    +25 % de batería), valor del vertimiento a 0, 46 y 92 USD/MWh.
  - T10: exponencial estirada preferida por AIC en los 51 sitios (β mediano 0,28); error
    estándar relativo de κ de 1,7 a 4,4 %.
  - T11: sensibilidad ±30 %: la tasa de descuento (±17–19 %) y el CAPEX FV (±14–16 %) mueven más
    el costo que el CAPEX de la batería (±9–10 %) y el VoLL (±0,4–2,5 %).
- **Pendientes:** DOI de 44 artículos citados en los capítulos 1–3 de la tesis; diagramas en
  Canva; comentarios de la coorientación.

---

## Historia (versión de agosto de 2026)

- **Última actualización:** 2026-08-31
- **Estado:** Fases 0–7 implementadas, probadas y ejecutadas de punta a punta.
  31 tests pasando. Pipeline completo, figuras e informe PDF corriendo con
  `./run_todo.sh`; cuaderno reproducible disponible.

---

## 1. Cómo retomar desde otro computador

```bash
# 1. Ubicarse en la carpeta del proyecto
cd "ruta/a/Modelo intermitencia"

# 2. Si la carpeta viene de WhatsApp/AirDrop llega en solo lectura.
#    Darle permiso de escritura a los directorios (los .xlsx pueden
#    quedarse en solo lectura: eso protege los datos crudos).
chmod u+w . "5 series" "51 series" PSH

# 3. Crear el entorno e instalar dependencias
python3.12 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -e ".[dev,rapido,notebook]"

# 4. Verificar que todo está sano
./.venv/bin/python -m pytest tests/ -q          # deben pasar 31+ tests

# 5. Correr el pipeline
./.venv/bin/python pipeline/01_diagnostico.py
```

**Requisito de Python:** 3.11–3.12. Con 3.13/3.14 `numba` puede no tener
wheels; sin `numba` el código sigue funcionando (cae a NumPy puro) pero
la simulación es ~100× más lenta.

### Qué NO está en el repositorio

Los `.xlsx` de datos pesan 261 MB en total y no se movieron de su
ubicación original. `config.yaml` apunta a ellos con rutas relativas. Si
copias el proyecto a otra máquina, **copia también las tres carpetas de
datos** (`5 series/`, `51 series/`, `PSH/`).

El directorio `.cache/` contiene los Excel convertidos a pickle para no
releerlos (27 s → 0.3 s). Es regenerable: se puede borrar sin miedo.

---

## 2. Estructura del proyecto

```
Modelo intermitencia/
├── config.yaml              <- TODOS los parámetros. Ningún número mágico en el código.
├── pyproject.toml
├── BITACORA.md              <- este archivo
├── README.md
│
├── src/intermitencia/       <- el paquete
│   ├── config.py            Carga y valida config.yaml; resuelve la raíz del proyecto
│   ├── io_datos.py          Lectura robusta + caché + normalización de nombres
│   ├── pv.py                GHI -> generación; balance con la demanda
│   ├── almacenamiento.py    Simulación de SOC (numba) + pico secuente (Rippl)
│   ├── confiabilidad.py     LPSP estándar, cobertura de déficit, por año/periodo
│   ├── eventos.py           Eventos de déficit, B (Kim-Jo), M (Goh-Barabási)
│   ├── economia.py          CRF, LCOE, LCOS, costo marginal de ENS evitada
│   ├── dimensionamiento.py  Bisección para LPSP objetivo; óptimo 2-D (P_pv, E_bess)
│   ├── sustituto.py         Ley exponencial kappa(B,M) y regresión
│   └── viz.py               Estilo de figuras de la tesis + paleta validada
│
├── pipeline/                <- scripts numerados, se corren en orden
├── tests/                   <- pytest
├── resultados/              <- salidas (generado)
├── .cache/                  <- caché de lectura (generado, borrable)
│
└── legacy/                  <- los 7 scripts originales, sin tocar, como referencia
```

---

## 3. Hallazgos (en orden de gravedad)

### 3.1 La planta de 100 MW no puede servir 20 MW planos — CRÍTICO

Con PR = 0.80, la generación media de **las 51 series** está por debajo
de la demanda:

| | MW |
|---|---|
| Generación media mínima | 13.89 (La Reforma) |
| Generación media mediana | 17.46 |
| Generación media máxima | 19.43 (Cuestesitas) |
| Demanda | 20.00 |

**Series con generación media < demanda: 51 de 51.**

El balance energético anual es negativo, así que **ninguna capacidad de
batería alcanza alta confiabilidad**: el almacenamiento mueve energía en
el tiempo, no la crea. Se necesitan ~115 MW solo para equilibrar la
energía (mediana), y bastante más para tener excedente con el cual
cargar a través de rachas nubladas y pagar las pérdidas.

Esto explica por qué el modelo anterior necesitaba el heurístico
`conf_max * 0.99`: la curva de confiabilidad nunca llegaba cerca de 1, y
había que definir el "óptimo" relativo al máximo alcanzable en la grilla.

**Consecuencia:** el problema tiene que plantearse en 2-D sobre
`(P_pv, E_bess)`. Dimensionar solo la batería con la planta fija en
100 MW no tiene solución de alta confiabilidad.

### 3.2 El cálculo de B y M no medía intermitencia — CRÍTICO

El `ByM.py` original definía los eventos como cruces de la **suma
acumulada de excedentes** por múltiplos de `a_mu = P25(x)`.

- Una suma acumulada de una cantidad positiva es monótona: no tiene
  silencios ni ráfagas. La burstiness está definida para procesos
  puntuales; aplicarla aquí es un error de categoría.
- **Medido sobre los datos reales: el 49.0 % de los intervalos entre
  eventos son τ = 0**, porque un mismo paso cruzaba varios umbrales.
  Los τ = 0 no tienen sentido físico e inflan σ, empujando B hacia +1.
- `a_mu` se recalculaba por serie, así que cada sitio usaba una unidad
  distinta y los valores no eran comparables entre sitios.

**Impacto medido (serie Chinú):**

| | Método antiguo | Método nuevo |
|---|---|---|
| B | −0.041 | −0.599 |
| M | −0.374 | **+0.139** |

**El signo de M se invierte.** Los valores de B y M reportados hasta
ahora no son utilizables.

### 3.3 El objetivo de la regresión era un artefacto — CRÍTICO

`Modelo.py:461` definía la capacidad de referencia como la menor que
alcanza el 99 % de `conf_max`, donde `conf_max` es la confiabilidad en el
**extremo superior de la grilla** (`PORCENTAJE_MAX = 0.30`, escogido a
mano). Si se extiende la grilla, toda la variable objetivo se desplaza.

Se regresionaba B y M contra un artefacto de los límites del barrido.
Sustituido por: (a) pico secuente de Rippl como cota sin parámetros, y
(b) el óptimo económico donde el costo marginal iguala el VoLL.

### 3.4 El simulador era optimista — ALTO

Faltaban límite de potencia (se calculaba y nunca se usaba), eficiencias
(estaban en 1.0), DoD, autodescarga, vertimiento y conteo de ciclos.

**Impacto medido:** la cobertura de déficit cae **6.3 puntos
porcentuales** en promedio al corregirlo, a igual capacidad.

### 3.5 `LPSP` estaba mal definida — ALTO

Usaba `ENS / energía_de_déficit` en vez de `ENS / demanda_total`. Es una
métrica de cobertura válida, pero no es la LPSP de la literatura y no es
comparable. Ahora se reportan **las dos, con nombres distintos**:
`lpsp` y `cobertura_deficit`.

### 3.6 Inconsistencia de 20 % en el modelo FV — MEDIO

`área_total × 0.17` da **79.88 MW** de pico, no 100 MW. Un módulo de
550 W en 2.279 × 1.134 m tiene η = **21.3 %**, no 17 %.

En la práctica ese error equivalía a aplicar sin declararlo un
performance ratio de 0.799. Con `performance_ratio: 0.80` los resultados
coinciden dentro del 0.15 %, pero ahora el supuesto es explícito.
`modelo_legacy: true` reproduce el factor antiguo exacto.

### 3.7 Los nombres de serie estaban en Unicode NFD — MEDIO

Los `.xlsx` vienen de macOS con tildes descompuestas (`'Chinu' + U+0301`).
Se ven idénticas en pantalla pero no son iguales como cadenas. **21 de
las 51 series tienen tilde**, así que cualquier merge entre un archivo
NFD y uno NFC las descarta en silencio. Corregido con normalización NFC
en `io_datos.normalizar_nombre`.

### 3.8 Los resultados "antes vs después" eran in-sample — MEDIO

`Modelo.py:784` predecía sobre los mismos datos con que se ajustó. Hay
que usar `predicciones_loo`, que ya se calculaba pero no se usaba para
el reporte.

### 3.9 La figura del mapa de calor no correspondía al modelo — MEDIO

`Graficasmodelo.py` tiene los coeficientes quemados (`a=-3.7991, ...`) y
usa `LI=0.30, LS=0.50`, mientras `Modelo.py` usa `CAP_MIN=0.1,
CAP_MAX=1.0`. La figura dibuja `0.30 + 0.20·σ(z)` y el modelo produce
`0.10 + 0.90·σ(z)`.

### 3.10 Otros

- Eje dual en `Capacidad inicial.py:131`: el eje derecho (MWh) no es una
  reetiquetación lineal del izquierdo (%) porque la conversión depende de
  la PSH, que varía por serie. Es engañoso.
- `ByM.py:257` usaba `spearmanr` sin importarlo → `NameError`.
- `ByM.py:14` leía de `"51 seriesH/"` (carpeta inexistente).
- `calculo_psh.py:9` creaba una columna `date` muerta e indexaba por la
  columna sin convertir.
- `Modelo.py` leía las series sin `pd.to_datetime` → posible orden
  lexicográfico, y la simulación depende del orden.
- `promedio_BM_por_serie.xlsx` tiene **53 filas para 51 series**.
- `SEMILLA = 42` nunca se usaba; 5 imports de sklearn sin usar.

---

## 4. Decisiones tomadas

| Decisión | Razón |
|---|---|
| Datos crudos **no se mueven** | Pesan 261 MB; `config.yaml` apunta a su ubicación. |
| Los `.xlsx` quedan en solo lectura | Protege los datos de una sobrescritura accidental. |
| Caché en pickle, no parquet | Evita la dependencia de `pyarrow`. Regenerable. |
| `numba` es **opcional** | Si no hay wheels el código corre igual, solo más lento. |
| Se conserva `burstiness_legacy_cruces` | Permite cuantificar en la tesis cuánto cambian B y M. |
| Se conserva `modelo_legacy` en el FV | Permite reproducir resultados previos bit a bit. |
| Se reportan **ambas** métricas de confiabilidad | `lpsp` para comparar con literatura, `cobertura_deficit` para continuidad. |
| Costos como **placeholders marcados** | No se inventan cifras regulatorias; van marcados `# REVISAR`. |

---

## 5. Estado por fase

| Fase | Descripción | Estado |
|---|---|---|
| 0 | Reproducibilidad: paquete, config, caché, tests | ✅ Hecho |
| 1 | Fidelidad del simulador (potencia, η, DoD, vertimiento, ciclos, numba) | ✅ Hecho |
| 2 | Métricas correctas (LPSP estándar, por año, pico secuente) | ✅ Hecho |
| 3 | B y M bien definidas (eventos, Kim-Jo, Fisher-z) | ✅ Hecho |
| 4 | Óptimo económico (CRF, LCOE, LCOS, VoLL, óptimo 2-D) | ✅ Hecho |
| 5 | Modelo sustituto κ(B,M) | ✅ Hecho |
| 6 | Figuras | ✅ 7 figuras generadas |
| 7 | Informe PDF y cuaderno reproducible | ✅ Generados y verificados |

### Rendimiento

Simulación de 27 años (236 520 pasos): **0.0027 s** con numba, frente a
un bucle de Python. Esto es lo que hace viable el barrido 2-D.

---

## 5b. Resultados obtenidos

### Óptimo económico (paso 04)

Resolviendo en 2-D sobre `(P_pv, E_bess)`, con convergencia en las 51 series:

| | Diseño anterior | Óptimo económico (mediana) |
|---|---|---|
| Planta | 100 MW (fija) | **151 MW** (rango 131–198) |
| Batería | se barría 5–30 % de la energía diaria | **335 MWh = 53 %** (rango 51–56 %) |
| Batería en horas de demanda | — | 16.7 h |
| LPSP | ~23 % (techo alcanzable) | **2.8 %** |
| LCOE | — | 240 USD/MWh |
| Vertimiento | no se contabilizaba | 21 % |

**El óptimo nunca estuvo dentro del rango de búsqueda anterior.** Se
barría 5–30 % y el óptimo está en 53 %.

### Ley exponencial y modelo sustituto (paso 05)

`LPSP(E) ≈ L₀·exp(−E/κ)` se sostiene con **R² mediana 0.92** (12 de 51
series superan 0.95). Es una buena aproximación de primer orden, no una
ley exacta: la curvatura residual sugiere que una exponencial estirada
`exp(−(E/κ)^β)` ajustaría mejor si se necesita más precisión.

Regresión (planta común de referencia, 150 MW):

```
ln κ = 11.80 + 0.384·B + 0.484·M − 1.253·PSH
R²_LOO = 0.709      mejora sobre el baseline de la media: +47.1 %
corr(ln κ, B) = +0.77    corr(ln κ, M) = −0.57    corr(ln κ, PSH) = −0.87
```

Los signos son físicamente correctos: más burstiness exige más
almacenamiento, más recurso exige menos.

#### Hallazgo metodológico importante

Si κ se calcula en la planta **óptima de cada serie**, el modelo
sustituto **falla** (R²_LOO = −0.04, peor que predecir la media, y todas
las correlaciones con |r| < 0.13). A planta **común** funciona
(R²_LOO = 0.71).

La razón: sobredimensionar la planta es un sustituto de tener
almacenamiento. Al optimizar la planta por sitio, el dimensionamiento
absorbe las diferencias de intermitencia y κ queda casi constante
(CV pasa de 0.75 a ~0.1). **Para aislar el efecto de la intermitencia hay
que comparar los sitios con la misma planta.** Esto está configurado en
`sustituto.planta_referencia_mw`.

### Figuras generadas (paso 06)

Todas en `resultados/figuras/` como PNG (revisión) y PDF (LaTeX).
Ninguna tiene coeficientes quemados: se construyen desde los resultados
en disco.

| Figura | Contenido |
|---|---|
| F1 | B y M: método anterior vs corregido, con la recta identidad |
| F2 | Curvas capacidad–confiabilidad (cobertura y LPSP en log) |
| F3 | **Mapa LCOE(P_pv, E_bess)** con isolíneas de LPSP y el óptimo |
| F4 | **κ vs B, M y PSH** — el vínculo intermitencia → almacenamiento |
| F5 | Predicho vs observado **fuera de muestra** (LOO) |
| F6 | Óptimos por serie contra el rango que se barría antes |
| F7 | Frente de Pareto costo–confiabilidad |

Sobre la paleta: los colores del gráfico de B y M original (`#fee08b`,
`#abd9e9`) reprueban la validación de accesibilidad (fuera de la banda de
luminancia, el azul lee como gris, contraste 1.26:1 y 1.48:1 contra un
mínimo de 3:1). Reemplazados por `#2a78d6` / `#eb6834` / `#1baf7a`, que
pasan las seis verificaciones.

---

## 6. Pendientes

Actualizado el 15 de diciembre de 2026. Los pendientes de agosto (costos citados, cinco
zonas, ENSO, exponencial estirada) ya están resueltos en los pasos 15 a 18.

Por orden de importancia:

1. **Volver a correr el pipeline con la base DC del CAPEX FV (resuelto en el código el
   16-dic-2026, falta correr).** El costo del ATB (1560 USD/kW AC, ILR 1,34, seguimiento a
   un eje) se aplicaba a la potencia DC del modelo; ahora `economia.base_potencia_pv: "dc"`
   lo divide por 1,34 (1164 USD/kW_dc; O&M 16,4 USD/kW_dc-año) y `"ac"` conserva lo
   anterior. Las tablas de `resultados/articulo2/`, el capítulo 4, el artículo 2 y la
   Entrega 3 tienen todavía los costos en base AC. Hay que correr `./run_todo.sh rapido`
   con los datos y actualizar las cifras de costos (T08, T09, T11, costo de cada punto de
   LPSP agrandando la planta). Estimación previa en
   `codigo/experimentos/recostear_base_capex_pv.py` (mediana de los 51 sitios):

   | Sistema | Meta | Base AC: planta / batería / USD/MWh | Base DC: planta / batería / USD/MWh |
   |---|---|---|---|
   | Mínimo costo | 5 % | 7,0D / 18,8 h / 352 | 7,0D / 18,4 h / 306 |
   | Mínimo costo | 2 % | 8,0D / 20,0 h / 359 | 8,5D / 19,6 h / 308 |
   | Mínimo costo | 1 % | 9,0D / 20,9 h / 378 | 9,5D / 20,4 h / 321 |
   | Planta común | 5 % | 7,5D / 17,9 h / 356 | 7,5D / 17,9 h / 307 |
   | Planta común | 2 % | 7,5D / 23,7 h / 371 | 7,5D / 23,7 h / 324 |
   | Planta común | 1 % | 7,5D / 31,6 h / 419 | 7,5D / 31,6 h / 372 |

   No cambian B, M, κ, el modelo de ln κ ni el costo de la batería. Queda como supuesto
   conservador que se paga el seguidor sin modelar su ganancia (GHI horizontal).
2. **Coherencia del servicio (decidido el 16-dic-2026, falta correr; escenarios de compra
   y venta en el paso 21, ver sesión 6).** El director decidió
   que la energía no servida la cubre la red y se valora a la tarifa completa de la energía
   (G+T+D+C+PR+R). `economia.valor_ens: "red"` con 414 COP/kWh = 120,2 USD/MWh (usuario no
   regulado industrial NT4, promedio de las ADD; Superservicios, boletín del 1T 2026, Tablas
   50–53); `"voll"` conserva lo anterior. Estimación con la frontera guardada
   (`experimentos/recostear_base_capex_pv.py`, CAPEX en DC):

   | Sistema | Meta | DC + VoLL (USD/MWh) | DC + red (USD/MWh) |
   |---|---|---|---|
   | Mínimo costo | 5 % | 306 | 284 |
   | Mínimo costo | 2 % | 308 | 299 |
   | Mínimo costo | 1 % | 321 | 317 |

   Con metas fijas el sistema de mínimo costo no cambia. Lo que sí cambia es la lectura
   económica: la LPSP donde el costo marginal de la batería iguala la tarifa queda por encima
   de 30 % en 49 de 51 sitios (mediana 84 %, fuera del rango de la ley), así que la batería
   del tramo de varios días no se paga con la energía que evita comprar. El suministro firme
   FV + BESS cuesta unas 2,4–2,6 veces la tarifa. Hay que reescribir con este marco el
   capítulo 4 (costo de la confiabilidad, figura 4.7), la discusión y el artículo 2, y
   decidir si el vertimiento se vende a la red en el caso base (hoy vale 0).
3. **VoLL (ahora solo alternativa):** confirmar en la página de la UPME a qué escalón del costo de racionamiento
   corresponde el valor de 1881,33 COP/kWh (`config.yaml`, marcado PENDIENTE).
4. **Validación espacial con coordenadas.** Ya existe `datos/coordenadas_subestaciones.csv`
   (aproximadas al municipio). T07 pedía bloques geográficos; hoy los bloques son por
   correlación de anomalías. Conviene agregar la CV por k-means de coordenadas como
   robustez, o explicar en la tesis por qué no se usan.
5. **T02 (atrasada):** licencia de las series, versión exacta de la NSRDB (PSM v3 o v4) y
   fecha de descarga en `DATOS.md`; decidir con ISA si las 51 series se publican; depósito
   en Zenodo u OSF.
6. **T16:** referencias de los capítulos 2 y 3 contra su DOI; comentarios de la
   coorientación; PDF de las figuras de los capítulos 3 y 4 en `figuras/`.
7. **Previsión perfecta:** el acta de T01 habla de un horizonte de 48 h, pero la cota de
   programación lineal usa ventanas de 60 días (`reglas_articulo2.lp_dias_por_ventana`).
   Es una cota más fuerte; basta con decirlo así en el texto.
8. **Entrega 3:** dice 93 tests (hoy son 109) y da dos rangos distintos para las baterías de
   los proyectos solares reales (72–87 h en la Tabla 2 y 48–120 h en la sección 6).
9. **Repositorio:** la tesis en LaTeX no se versiona (`tesis_latex/` en `.gitignore`), así
   que los capítulos llegan al director por otra vía. Duplicados por borrar (D4, pedir
   confirmación): `datos/51 series/*.py` y `codigo/PSH/calculo_psh.py`, idénticos a
   `codigo/legacy/`. Falta el CI mínimo (D5).
10. **Hito H5–H6:** etiqueta v1.0.0 y DOI de Zenodo, envío del artículo 2, guía de formato
    de la EIA.

---

## 7. Registro de sesiones

### 2026-08-31 — Sesión 1

- Revisión completa de los 7 scripts originales.
- Creado el entorno (`.venv`, Python 3.12) e instaladas las dependencias.
- Implementadas las fases 0–4: `config`, `io_datos`, `pv`,
  `almacenamiento`, `confiabilidad`, `eventos`, `economia`,
  `dimensionamiento`.
- 31 tests pasando, incluyendo casos con solución analítica
  (Rippl, conservación de energía, monotonía de la curva).
- Hallazgos 3.1 a 3.10 documentados y, donde aplica, medidos sobre los
  datos reales.
- Implementadas y ejecutadas las fases 5 y 6: `sustituto.py`, `viz.py`,
  los 6 pasos del pipeline y las 7 figuras.
- Descubierto el efecto de la planta de referencia sobre el modelo
  sustituto (ver sección 5b): el resultado pasa de R²_LOO = −0.04 a
  +0.71 según se compare a planta óptima o a planta común. Es el
  hallazgo metodológico más sutil de la sesión y estuvo a punto de
  quedar registrado como un resultado negativo falso.

### 2026-08-31 — Sesión 2

- Auditada esta bitácora contra una ejecución nueva y los archivos de
  resultados. Se corrigieron tres cifras desactualizadas: fracción de
  `tau = 0` (49.0 %), valores legacy de Chinú y número de series con
  R² exponencial mayor que 0.95 (12 de 51).
- Ejecutadas las 31 pruebas y los siete pasos. El flujo terminó sin errores.
- Corregida la reproducibilidad de `run_todo.sh`: Matplotlib y Fontconfig
  usan cachés locales, backend `Agg`, y el paso 07 ahora forma parte del flujo.
- Declaradas las dependencias del informe y del cuaderno en `pyproject.toml`.
- Creado y ejecutado `Modelo_intermitencia_explicado.ipynb`: 28 celdas,
  13 celdas de código ejecutadas y cero errores; conserva tablas y figuras.
- Generado y revisado visualmente `resultados/Informe_intermitencia.pdf`:
  9 páginas A4. Se incrustó DejaVu Sans para fórmulas Unicode y se corrigió
  el ajuste de texto de la tabla de hallazgos.

### 2026-11-04 — Sesión 3 (resultados del artículo 2)

- Qué se hizo:
  - A1: `intermitencia.resolucion: "diaria"` por defecto; el paso 02 calcula siempre `B_diaria`, `M_diaria`, `B_horaria` y `M_horaria`, y el bucle por hora solo corre en modo horario.
  - A3: `intermitencia.planta_eventos: "referencia"` (B y M con la planta de 150 MW; `"planta"` conserva lo anterior). Sensibilidad a 100, 125, 150 y 200 MW en `10_sensibilidad_BM_planta.xlsx`.
  - A4 y A5: `comparar_modelos`, `bootstrap_coeficientes` (por sitios o por bloques), `vif`, `bloques_por_correlacion` y `cv_por_bloques` en `sustituto.py`. Los indicadores simples (`indicadores_simples`, `indice_claridad_diario`, `racha_maxima`) están en `eventos.py`. Como no hay coordenadas, los bloques de la CV agrupan sitios por la correlación de sus anomalías diarias de GHI (6 bloques).
  - A6: `ajustar_kappa_estirada` y `error_estandar_kappa`.
  - C3: `ens_minima_prevision_perfecta` (LP). Con objetivo ENS coincide con R1: brecha 2e-11 MWh en 306 ventanas de 60 días.
  - Costo de la confiabilidad: `costo_anual_bess_por_mwh`, `costo_por_punto_lpsp`, `lpsp_optima_por_voll` y `minimo_costo_para_lpsp`.
  - Pasos nuevos `10_resultados_articulo2.py` (~45 min), `11_analisis_articulo2.py`, `12_reglas_articulo2.py` y `13_cifras_articulo2.py`. Salidas en `resultados/articulo2/`.
  - Figuras `figuras_articulo2/fig_a2_7` a `fig_a2_10` (datos reales).
  - Sección 4 del artículo 2.
  - Tests: 81 pasan.
- Resultados (51 series reales, planta de 150 MW):
  - kappa: mediana 252 MWh, rango 79 a 6875. R² de la ley: mediana 0.895.
  - Valor de B: R²_LOO pasa de 0.796 (PSH) a 0.888 (PSH+B), con F = 41. El IC bootstrap de beta_B no incluye cero ni por sitios ni por bloques.
  - B le gana a los indicadores simples y cumple el criterio D5.
  - M no aporta dado B (p = 0.67).
  - Costo de cada punto de confiabilidad a planta común: 2.2 MUSD/año (5→2 %) y 8.9 MUSD/año (2→1 %).
  - Costo marginal de la ENS evitada con batería: entre 1800 y 9000 USD/MWh, es decir, 3 a 16 veces el VoLL.
  - Reglas: R2 empeora la LPSP entre 1.8 y 3.1 veces; R3 deja la LPSP en 36.6 %.
- Qué se decidió y por qué:
  - La ventana de ajuste de kappa sigue en 0.001–0.30, como se había preespecificado. La robustez con LPSP ≤ 10 % y ≤ 5 % no cambia las conclusiones.
  - Los eventos sobre kt (A2) no se implementaron; kt se usa como indicador competidor. Por eso se ajustó el texto de §3.2.
- Qué quedó a medias: la Discusión y las Conclusiones del artículo; A2.
- Siguiente paso concreto: revisar la Sección 4 con el director y escribir la Discusión.

### 2026-12-15 — Sesión 4 (revisión del director)

- Qué se hizo:
  - Revisión del estado frente al plan de trabajo y de la Entrega 3 contra las salidas del
    pipeline (sin los Excel crudos: no se volvieron a correr los pasos 10–19).
  - Paso 17: las duraciones E/P, la capacidad al final de la vida, los precios del
    vertimiento y la variación de la sensibilidad pasan a `config.yaml` (sección
    `economia_h3`), con los mismos valores. El punto de mitad de vida de la regla de Simpson
    sale ahora de la capacidad de fin de vida (antes estaba fijo en 0,9). Test nuevo.
  - README (97 tests, paso 20, nota sobre los pasos 01–09), `figuras/README.md` (nombres
    F5–F12 del capítulo 2, figuras del capítulo 3 que pasaron a texto, 4.9, 4.10 y
    capítulo 5) y §6 de esta bitácora.
  - Tests: 97 pasan.
- Qué se decidió y por qué: nada de método ni de costos; los puntos 1 a 3 de §6 quedan para
  el director y la autora.
- Qué quedó a medias: nada de esta sesión.
- Siguiente paso concreto: decidir la base del CAPEX FV y el marco del servicio (§6, puntos
  1 y 2) y, si cambia algo, volver a correr `./run_todo.sh rapido` con los datos.

### 2026-12-16 — Sesión 5 (costos FV en base DC y orden del repositorio)

- Qué se hizo:
  - `economia.base_potencia_pv` ("dc" por defecto, "ac" = anterior) y
    `economia.relacion_dc_ac_pv` = 1,34 (ILR del ATB 2024). `Economia` expone
    `capex_pv_usd_kw_modelo` y `opex_pv_usd_kw_anio_modelo`, que usan `costear` y el paso 17.
    Tests nuevos con el valor analítico. Fuente agregada en `revision/docs/fuentes_costos.md`.
  - `experimentos/recostear_base_capex_pv.py`: vuelve a costear la frontera guardada del
    paso 10 en las dos bases. Con "ac" reproduce las cifras de la Entrega 3.
  - D4: borrados `datos/51 series/*.py` y `codigo/PSH/calculo_psh.py` (copias idénticas de
    `legacy/`).
  - Tests: 99 pasan.
- Qué se decidió y por qué: el director pidió dejar los costos «como deben ser». Se
  convierte con el ILR que publica la misma fuente; no se inventó ningún costo nuevo.
- Qué quedó a medias: volver a correr los pasos 10–19 con los datos (no están en el
  computador del director).
- Siguiente paso concreto: Melisa corre `./run_todo.sh rapido` y actualiza las cifras de
  costos del capítulo 4, del artículo 2 y del README.
- Después, en la misma sesión: el director decidió valorar la ENS a la tarifa de la red con
  todos sus componentes. `economia.valor_ens` ("red" vigente, "voll" anterior),
  `precio_red_cop_kwh` = 414 y `trm_cop_usd` = 3443,59; `costear`, el costo marginal de la
  ENS evitada, `lpsp_optima_por_voll`, la sensibilidad de T11 y las figuras 4.7, 4.9 y 5.1
  usan el valor vigente. Tests: 101 pasan.

### 2026-12-16 — Sesión 6 (escenarios de compra y venta con la red)

- Qué se hizo:
  - Módulo `intermitencia/escenarios_red.py`: simula una rejilla de planta (0 a 20D) ×
    batería (0 a 48 h) más la batería mínima de cada meta, y la vuelve a costear sin
    simular para cada mercado (precio de compra, precio de venta). Mejor opción por sitio,
    libre o con meta de firmeza; clasificación solo red / FV + red / FV + BESS + red.
    `economia.costo_anual_fv_por_mw` nuevo.
  - Paso 21 (`21_escenarios_red.py`, en `run_todo.sh`): cinco mercados (aislado con VoLL,
    red sin venta, venta a bolsa, a precio de subasta, medición neta), sensibilidad de un
    parámetro a la vez de 0,5 a 1,5 veces (compra, venta, CAPEX FV, CAPEX + O&M de la
    batería, tasa), mapa de decisión compra × venta y CAPEX con el que entra la batería.
    Guarda la rejilla para no volver a simular. Figura 4.11.
  - Precios con fuente en `config.yaml` (`escenarios_red`): bolsa 187,35 COP/kWh
    (Superservicios, Tabla 21) y subasta 315,87 COP/kWh.
  - Experimento sintético (`experimentos/escenarios_red_sintetico.py`, 12 sitios).
  - Tests: 109 pasan (8 nuevos en `test_escenarios_red.py`, con casos analíticos).
- Resultados (SINTÉTICOS, no son las 51 series), tarifa de 414 COP/kWh:
  - Óptimo libre: FV sin batería de 1,5–2D en 8 de 12 sitios; solo red en los 4 de PSH
    baja; ahorro mediano frente a solo red de 2 %.
  - El precio de venta casi no mueve el óptimo libre (la planta es pequeña y vierte poco);
    con medición neta conviene la planta más grande simulada (ahorro 28 %).
  - La batería solo entra al óptimo libre con su CAPEX y O&M al 10 % (3 de 12 sitios).
  - Con metas de firmeza el costo es 1,7 (medición neta) a 3,1 veces la tarifa; vender el excedente lo baja
    (meta de 5 %: 315 sin venta, 281 a bolsa, 249 USD/MWh a precio de subasta).
  - Mapa de decisión: por debajo de ~350 COP/kWh de compra lo mejor es solo red (salvo
    medición neta); el ahorro crece con la tarifa (17–22 % con el CU regulado de 921).
- Qué se decidió y por qué: el mercado base de la sensibilidad es «venta a bolsa», porque
  así se liquida el excedente de un autogenerador. El O&M de la batería escala con su
  CAPEX en la sensibilidad (en la fuente es el 4 % del CAPEX).
- Qué quedó a medias: correr el paso 21 con los datos reales.
- Siguiente paso concreto: `./run_todo.sh rapido` con los datos; revisar si algún óptimo
  queda en el borde de la rejilla (`n_en_borde`) y escribir la sección en el capítulo 4.

### Plantilla para la próxima sesión

```
### AAAA-MM-DD — Sesión N

- Qué se hizo:
- Qué se decidió y por qué:
- Qué quedó a medias:
- Siguiente paso concreto:
```
