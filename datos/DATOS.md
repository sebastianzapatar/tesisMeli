# Datos del proyecto

Los libros de Excel de esta carpeta **no se versionan** (ver `.gitignore`); se
conservan localmente y se entregan por separado. El único archivo de datos
versionado es `enso/roni_ersstv6.csv`, que es pequeño y público.

`codigo/config.yaml` (sección `rutas`) apunta a estos archivos. Antes de
correr el análisis, compruebe que los hashes SHA-256 coinciden:

```bash
cd datos
sha256sum "51 series"/*.xlsx enso/*.csv
```

```powershell
Get-FileHash -Algorithm SHA256 "51 series\*.xlsx", "enso\*.csv"
```

## Archivos

| Archivo | Contenido | Período y resolución | Tamaño (bytes) | SHA-256 |
|---|---|---|---|---|
| `51 series/df_series_todas_las_subestaciones.xlsx` | GHI (W/m²) de las 51 subestaciones; columna `fecha` + una columna por sitio | 1998-01-01 00:30 a 2024-12-31 23:30, horaria, marcas en la media hora, UTC−5; 236 520 registros por sitio | 55 246 562 | `3227b96b13f81f0bb9df55b618a46157b63e36bd823859f65ea7e63ef25f3f65` |
| `51 series/df_series_todas_las_subestaciones con GHI.xlsx` | Las mismas series (versión usada para la PSH) | igual | 55 246 562 | `5e526f40b513f366181a71940cf1520f18720e1bdf2b6cb0e95392d73b437e1a` |
| `51 series/5 series GHI juntas.xlsx` | GHI de las cinco zonas de aplicación (Antioquia, Suroccidente, Nordeste, Caribe, Oriente) | 1998-01-01 00:00 a 2025-12-31 23:00, horaria, marcas en la hora; 245 280 registros | 8 308 667 | `6ec6720ac2d2a738a4bd0d237ffd9109a75cc3f9245d609043aae36cbf85cfc8` |
| `51 series/PSH_resultados.xlsx` | PSH por sitio (resumen, climatología mensual, promedio anual, PSH diarias) | 1998–2024 | 2 781 232 | `4ef0040b15cb883530afca12bb5e28aac1a61e3a0034dcb62a3fc7e1c05187d9` |
| `51 series/resultados_cuenta_tienda (2).xlsx` | Cálculo de referencia de las cinco zonas | — | 5 444 | `a2ad3ec8535fa3cb84db2117a2fc61372c58fa8c7355495dc390734d850afaf8` |
| `enso/roni_ersstv6.csv` | Índice RONI (Relative Oceanic Niño Index, ERSSTv6) por estación de tres meses, con la fase y la intensidad de cada año ENSO (julio a junio) | 1997-98 a 2024-25 | 2 886 | `bc4ced6a3821d3ebb05c1c1a97ab7c14d5c42db600c05f4705badfaee60e65d0` |

## Origen

- **GHI.** Series secundarias de irradiancia global horizontal satelital,
  consistentes con el Physical Solar Model de la National Solar Radiation
  Database (NSRDB, NREL; Sengupta et al., 2018), que valida la GHI contra
  medición en tierra con sesgos medios dentro del 5 %. El 29 de febrero se
  excluye, de modo que todos los años tienen 8760 h. Las series de las zonas
  se alinean con las de los sitios antes de cualquier comparación.
- **Coordenadas.** Los archivos no traen la latitud y la longitud de los
  sitios; por eso los bloques espaciales de la validación cruzada se forman
  por correlación de las anomalías diarias de GHI y no por distancia.
  Para el mapa del visor (paso 20) se agregó `coordenadas_subestaciones.csv`,
  con ubicaciones aproximadas al municipio de cada subestación; solo se usan
  para dibujar y no entran en ningún cálculo.
- **RONI.** NOAA Climate Prediction Center, índice RONI basado en ERSSTv6
  (https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php).
  La fase de cada año ENSO (El Niño, neutral, La Niña) y su intensidad se
  tomaron de la clasificación de Golden Gate Weather Services basada en el
  RONI (https://ggweather.com/enso/roni.htm). Entre 1998-99 y 2023-24 hay
  8 años de El Niño, 5 neutrales y 13 de La Niña.

## Controles de calidad

Antes de cualquier cálculo, la lectura de datos (`codigo/src/intermitencia/io_datos.py`)
y los tests revisan cada serie: valores negativos, nocturnos distintos de cero, huecos, duplicados,
orden cronológico, máximos físicos y codificación de los nombres. Ninguna de
las 51 series falló ningún control.
