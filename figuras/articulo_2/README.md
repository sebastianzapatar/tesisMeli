# Figuras del artículo 2

Figuras 3 a 18 del artículo *Clustering of Solar Deficit Days Sets the Storage Needed for Reliable Photovoltaic Supply: Evidence from 51 Sites in Colombia*, en PDF (la versión del manuscrito) y PNG, numeradas como en el artículo.

Son copias: cada figura se genera con su script en `figuras/capitulo_3/` o `figuras/capitulo_4/` (`python figuras/generar_todas.py`), a partir de las tablas del pipeline. Si se regeneran, hay que volver a copiarlas aquí.

No están aquí la figura 1 (línea de tiempo regulatoria) ni la figura 2 (diagrama del flujo metodológico): son diagramas que se hacen en Canva.

| Figura | Archivo | Script | Contenido |
|---|---|---|---|
| 3 | `Figura_03_fig_eventos_deficit` | `figuras/capitulo_3/fig_3_5_eventos_deficit.py` | Definición de los eventos de déficit diario (sitio sintético) |
| 4 | `Figura_04_fig_tiempos_entre_eventos` | `figuras/capitulo_3/fig_3_6_tiempos_entre_eventos.py` | Qué miden B y M: supervivencia de τ, mapa de retorno y plano B–M |
| 5 | `Figura_05_fig_estiramiento_curva` | `figuras/capitulo_3/fig_3_7_estiramiento_curva.py` | Cómo la intermitencia estira la curva capacidad–confiabilidad y define κ |
| 6 | `Figura_06_fig_sustitucion_planta` | `figuras/capitulo_3/fig_3_3_sustitucion_planta.py` | Sustitución entre planta y batería; principio de planta común |
| 7 | `Figura_07_Series_barajadas` | `figuras/capitulo_3/fig_3_9_series_barajadas.py` | Construcción de las series barajadas (Ibagué) |
| 8 | `Figura_08_fig_reglas_operacion` | `figuras/capitulo_3/fig_3_10_reglas_operacion.py` | Tres reglas de operación para la misma batería (sitio sintético) |
| 9 | `Figura_09_Intermitencia_sitios` | `figuras/capitulo_4/fig_4_1_intermitencia_sitios.py` | Intermitencia de los 51 sitios: B, M, B horaria y B con otras plantas |
| 10 | `Figura_10_fig_curvas_reales` | `figuras/capitulo_4/fig_4_2_curvas_reales.py` | Curvas capacidad–confiabilidad y capacidad por meta frente a κ |
| 11 | `Figura_11_fig_kappa_predictores` | `figuras/capitulo_4/fig_4_3_kappa_predictores.py` | Qué explica κ: PSH, predicciones LOO y residuos parciales de B y M |
| 12 | `Figura_12_fig_efecto_BM` | `figuras/capitulo_4/fig_4_4_efecto_BM.py` | Valor agregado de B y M: R² LOO, efecto por desviación y batería |
| 13 | `Figura_13_Orden_dias` | `figuras/capitulo_4/fig_4_5_orden_dias.py` | Batería debida al orden de los días (series barajadas) |
| 14 | `Figura_14_Zonas_aplicacion` | `figuras/capitulo_4/fig_4_6_zonas.py` | Aplicación a las cinco zonas nuevas con el modelo PSH + B + M |
| 15 | `Figura_15_fig_costo_confiabilidad` | `figuras/capitulo_4/fig_4_7_costo_confiabilidad.py` | Costo de cada punto de confiabilidad y sistema de mínimo costo |
| 16 | `Figura_16_fig_economia_h3` | `figuras/capitulo_4/fig_4_9_economia_h3.py` | Costos separados, duración, vertimiento y tornado (hito H3) |
| 17 | `Figura_17_Reglas_resultados` | `figuras/capitulo_4/fig_4_8_reglas_operacion.py` | Reglas de operación R1, R2, R3 y previsión perfecta |
| 18 | `Figura_18_fig_enso` | `figuras/capitulo_4/fig_4_10_enso.py` | Intermitencia y confiabilidad por fase ENSO (hito H4) |

La figura complementaria de comparación con proyectos reales (no está en el artículo) se genera con `figuras/capitulo_5/fig_5_1_proyectos_reales.py`.
