# Figuras de la tesis (capítulos 1 a 5)

Cada figura está en `capitulo_N/` junto al script que la hace. Las que dicen *Canva* o *hecha aparte* no tienen script. Cómo se calcula cada una: [COMO_SE_CALCULA.md](COMO_SE_CALCULA.md).

## Capítulo 1. Introducción

Solo se guardan los PDF (versiones finales usadas en la tesis), numerados de F1 a F4 en el orden del capítulo.

| Fig. | Figura | Script | Datos |
|---|---|---|---|
| 1.1 | [F1.Generation](capitulo_1/F1.Generation.pdf) | [`fig_1_1_generacion_renovable.py`](capitulo_1/fig_1_1_generacion_renovable.py) | `capitulo_1/datos/Inversiones.xlsx` |
| 1.2 | [F2.Tres_dias_horizontal](capitulo_1/F2.Tres_dias_horizontal.pdf) | [`fig_1_2_tres_dias.py`](capitulo_1/fig_1_2_tres_dias.py) | 51 series de GHI |
| 1.3 | [F3.Linea_tiempo_normativa](capitulo_1/F3.Linea_tiempo_normativa.pdf) | Canva | ninguno |
| 1.4 | [F4.Estructura_tesis](capitulo_1/F4.Estructura_tesis.pdf) | Canva | ninguno |

## Capítulo 2. Marco teórico y revisión

Se guardan los PDF finales, numerados de F5 a F12. Los scripts guardan el archivo sin
el prefijo `F…`: si se regenera una figura, hay que renombrarla a mano.

| Fig. | Figura | Script | Datos |
|---|---|---|---|
| 2.1 | [F5.PRISMA_revision](capitulo_2/F5.PRISMA_revision.pdf) | Canva | cifras del artículo 1 |
| 2.2 | [F6.Curva_LPSP_kappa](capitulo_2/F6.Curva_LPSP_kappa.pdf) | [`fig_2_2_curva_lpsp_kappa.py`](capitulo_2/fig_2_2_curva_lpsp_kappa.py) | fórmula |
| 2.3 | [F7.Plano_BM_conceptual](capitulo_2/F7.Plano_BM_conceptual.pdf) | [`fig_2_3_plano_BM.py`](capitulo_2/fig_2_3_plano_BM.py) | sintéticos |
| 2.4 | [F8.Efecto_intermitencia_curva](capitulo_2/F8.Efecto_intermitencia_curva.pdf) | [`fig_2_4_efecto_intermitencia_curva.py`](capitulo_2/fig_2_4_efecto_intermitencia_curva.py) | sitios sintéticos |
| 2.5 | F9.Clasificacion_estudios [1](capitulo_2/F9.Clasificacion_estudios1.pdf), [2](capitulo_2/F9.Clasificacion_estudios2.pdf), [3](capitulo_2/F9.Clasificacion_estudios3.pdf), [4](capitulo_2/F9.Clasificacion_estudios4.pdf) | Canva | cifras del artículo 1 |
| 2.6 | [F10.Calidad_metodologica](capitulo_2/F10.Calidad_metodologica.pdf) | Canva (el script [`fig_2_6_calidad_metodologica.py`](capitulo_2/fig_2_6_calidad_metodologica.py) hace una versión anterior) | cifras del artículo 1 |
| 2.7 | [F11.Escalas_temporales](capitulo_2/F11.Escalas_temporales.pdf) | [`fig_2_7_escalas_temporales.py`](capitulo_2/fig_2_7_escalas_temporales.py) | ninguno |
| 2.8 | [F12.Marco_conceptual](capitulo_2/F12.Marco_conceptual.pdf) | Canva | ninguno |

## Capítulo 3. Metodología

> Los PDF de este capítulo todavía no están en el repositorio; se regeneran con
> `python figuras/generar_todas.py`. En la tesis el capítulo tiene cinco figuras
> (F13 a F17); según la Entrega 3, seis de las figuras anteriores pasaron a texto.

| Fig. anterior | Figura | Script | Datos | En la tesis |
|---|---|---|---|---|
| 3.1 | Diseño de la investigación | — | ninguno | pasó a texto |
| 3.2 | Flujo metodológico | — (Canva) | ninguno | por confirmar |
| 3.3 | fig_sustitucion_planta | [`fig_3_3_sustitucion_planta.py`](capitulo_3/fig_3_3_sustitucion_planta.py) | sitios sintéticos | pasó a texto |
| 3.4 | Muestra_PSH | [`fig_3_4_muestra_psh.py`](capitulo_3/fig_3_4_muestra_psh.py) | PSH y 5 zonas | sí |
| 3.5 | fig_eventos_deficit | [`fig_3_5_eventos_deficit.py`](capitulo_3/fig_3_5_eventos_deficit.py) | sitios sintéticos | sí |
| 3.6 | fig_tiempos_entre_eventos | [`fig_3_6_tiempos_entre_eventos.py`](capitulo_3/fig_3_6_tiempos_entre_eventos.py) | sitios sintéticos | pasó a texto |
| 3.7 | fig_estiramiento_curva | [`fig_3_7_estiramiento_curva.py`](capitulo_3/fig_3_7_estiramiento_curva.py) | sitios sintéticos (`datos_estiramiento.csv`) | F16 |
| — | fig_proyectos_reales | el mismo [`fig_3_7_estiramiento_curva.py`](capitulo_3/fig_3_7_estiramiento_curva.py) (segunda figura) | sitios sintéticos y `codigo/visor/proyectos_reales.json` | F17 |
| 3.8 | Esquema de validación | — | ninguno | pasó a texto |
| 3.9 | Series_barajadas | [`fig_3_9_series_barajadas.py`](capitulo_3/fig_3_9_series_barajadas.py) | 51 series de GHI | pasó a texto |
| 3.10 | fig_reglas_operacion | [`fig_3_10_reglas_operacion.py`](capitulo_3/fig_3_10_reglas_operacion.py) | sitios sintéticos | pasó a texto |

## Capítulo 4. Resultados

> Los PDF de este capítulo todavía no están en el repositorio; se regeneran con
> `python figuras/generar_todas.py`. En la tesis son F18 a F27.

Todas leen las tablas de `codigo/resultados/articulo2/` (pasos 10 a 18 del pipeline) con `resultados.py`; no simulan.

| Fig. | Figura | Script | Datos |
|---|---|---|---|
| 4.1 | Intermitencia_sitios | [`fig_4_1_intermitencia_sitios.py`](capitulo_4/fig_4_1_intermitencia_sitios.py) | `10_sitios`, `10_sensibilidad_BM_planta`, `14_sustitutos_sitios` |
| 4.2 | fig_curvas_reales | [`fig_4_2_curvas_reales.py`](capitulo_4/fig_4_2_curvas_reales.py) | `10_curvas`, `10_sitios`, `10_costo_planta_comun` |
| 4.3 | fig_kappa_predictores | [`fig_4_3_kappa_predictores.py`](capitulo_4/fig_4_3_kappa_predictores.py) | `10_sitios` |
| 4.4 | fig_efecto_BM | [`fig_4_4_efecto_BM.py`](capitulo_4/fig_4_4_efecto_BM.py) | `11_comparacion_modelos`, `11_bootstrap_coeficientes`, `11_efecto_BM` |
| 4.5 | Orden_dias | [`fig_4_5_orden_dias.py`](capitulo_4/fig_4_5_orden_dias.py) | `14_sustitutos_sitios` |
| 4.6 | Zonas_aplicacion | [`fig_4_6_zonas.py`](capitulo_4/fig_4_6_zonas.py) | `15_zonas` |
| 4.7 | fig_costo_confiabilidad | [`fig_4_7_costo_confiabilidad.py`](capitulo_4/fig_4_7_costo_confiabilidad.py) | `10_costo_planta_comun`, `10_minimo_costo`, `10_sitios`, `10_sustitucion_planta_bateria` |
| 4.8 | Reglas_resultados | [`fig_4_8_reglas_operacion.py`](capitulo_4/fig_4_8_reglas_operacion.py) | `12_reglas`, `12_cota_lp`, `10_sitios` |
| 4.9 | fig_economia_h3 | [`fig_4_9_economia_h3.py`](capitulo_4/fig_4_9_economia_h3.py) | `17_economia_h3` |
| 4.10 | fig_enso | [`fig_4_10_enso.py`](capitulo_4/fig_4_10_enso.py) | `18_enso_h4` |
| 4.11 | fig_escenarios_red | [`fig_4_11_escenarios_red.py`](capitulo_4/fig_4_11_escenarios_red.py) | `21_escenarios_red` (con una ruta como argumento dibuja la versión sintética) |

## Capítulo 5. Discusión

| Fig. | Figura | Script | Datos |
|---|---|---|---|
| 5.1 | fig_proyectos_reales | [`fig_5_1_proyectos_reales.py`](capitulo_5/fig_5_1_proyectos_reales.py) | `10_costo_planta_comun`, `10_minimo_costo`, `codigo/visor/proyectos_reales.json` |

> Ojo: este script y `fig_3_7_estiramiento_curva.py` guardan una figura con el mismo
> nombre (`fig_proyectos_reales.pdf`) en carpetas distintas. Son figuras diferentes;
> la del capítulo 3 es la F17.

## Archivos comunes

- `estilo.py`: colores, tamaños y la función `guardar`.
- `comun_tesis.py` y `sitios_ilustrativos.py`: sitios sintéticos y simulador para las figuras de los capítulos 1 a 3.
- `resultados.py`: lee las tablas de resultados para el capítulo 4.
- `generar_todas.py`: corre todos los scripts.
