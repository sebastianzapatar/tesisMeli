# Visor de las subestaciones

Página interactiva para recorrer las 51 subestaciones con los resultados de
la tesis: PSH, intermitencia (B, M y eventos de déficit) y la batería que
necesita cada una para la misma meta de confiabilidad (LPSP de 5, 2 o 1 %).

## Cómo se genera

Desde la carpeta `codigo/`, después de correr el pipeline (pasos 10 a 19):

```powershell
$env:PYTHONPATH = "src"
python pipeline/20_visor_subestaciones.py
```

Salidas en `resultados/visor/`:

- `visor_subestaciones.html`: se abre con doble clic; funciona sin internet.
- `tabla_subestaciones.xlsx`: todos los valores del visor en una tabla.

## Qué muestra

- **Mapa:** cada subestación coloreada por la batería para la meta elegida
  (horas de demanda, escala logarítmica).
- **Ficha:** PSH, B, M y κ; batería simulada (h y MWh para 20 MW) y la que
  daría el modelo adoptado sin simular; posición entre las 51; eventos,
  curva capacidad–confiabilidad, costos (planta común y mínimo costo),
  parte de la batería debida al orden de los días y años ENSO.
- **Lista:** las 51 ordenadas; un clic selecciona.
- **Franja:** LPSP de cada año ENSO con la batería de la meta y, para el año
  elegido, la PSH diaria con los días de evento de déficit.
- **Lectura de cada subestación:** cuánto multiplican κ su sol, su B y su M
  frente a una subestación típica (medianas), según el modelo adoptado.
- **Cómo se calcula y cómo se interpreta:** definición de intermitencia,
  día de evento, evento y τ; fórmulas de B (con la corrección de Kim y Jo),
  M y κ; cálculo paso a paso de B y M en la subestación seleccionada (se
  recalculan en la página y se comparan con el pipeline); efecto del PSH,
  B y M (por desviación estándar y del percentil 10 al 90); interpretación;
  y una calculadora del modelo con PSH, B y M.
- **Comparación con proyectos y valores reales:** horas de batería de este
  estudio frente a proyectos firmes (Masdar–EWEC, Ta'u, Red Sea) y de
  servicio de red (Hornsdale, Tongliao, Termozipa, UPME, Palmira 2, subasta
  2026); costo nivelado frente al precio de la subasta y al VoLL; y valores
  de contexto del sistema colombiano. Los proyectos y sus fuentes están en
  `proyectos_reales.json`; para agregar o corregir uno, edita ese archivo y
  vuelve a correr el paso 20.

Controles: meta (5, 2, 1 %), orden, ◀ ▶, «Recorrer» (pasa sola de una a
otra), flechas del teclado y barra espaciadora.

## Archivos

| Archivo | Qué es |
|---|---|
| `plantilla_visor.html` | Diseño de la página; el paso 20 le inserta los datos |
| `proyectos_reales.json` | Proyectos, precios y valores reales de la comparación, con sus fuentes |
| `colombia.json` | Contorno de Colombia (Natural Earth 1:50m, dominio público, vía `world-atlas` 2.0.2), sin San Andrés y Providencia |
| `../../datos/coordenadas_subestaciones.csv` | Latitud y longitud de cada subestación |

Las coordenadas son aproximadas, al municipio de la subestación (columna
`precision`), porque los datos de GHI no las traen. Brisas no tiene
coordenadas: aparece en la lista y en la ficha, pero no en el mapa. Para
corregir o completar una ubicación, edita el CSV y vuelve a correr el paso 20.
Las coordenadas solo sirven para dibujar el mapa; no entran en ningún cálculo.
