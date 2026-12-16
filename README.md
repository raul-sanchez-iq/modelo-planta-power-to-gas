# Modelo de planta Power-to-Gas en Python

Modelo en Python de una planta de depuración de aguas residuales de matadero
porcino (5000 m³/d) con valorización del biogás mediante Power-to-Gas, basado
en mi Trabajo de Fin de Grado en Ingeniería Química (Universidad de Valladolid, 2026).

## Módulos

| Módulo | Etapa | Tests | Estado |
|---|---|---|---|
| `src/reactor_ic.py` | Reactor anaerobio de circulación interna (IC) | `tests/test_reactor_ic.py` | ✅ Validado con los resultados del TFG |
| `src/daf.py` | Flotación por aire disuelto (DAF) de la línea de agua | `tests/test_daf.py` | ✅ Verificado con la especificación; discrepancias del TFG documentadas |
| `src/sedimentador.py` | Sedimentador primario (una o varias unidades en paralelo) | `tests/test_sedimentador.py` | ✅ Verificado con la especificación; discrepancias del TFG documentadas |

## Cómo usarlo

Requiere Python 3. Desde la carpeta del proyecto:

```
python src/reactor_ic.py
```

Ejecuta el caso de prueba del TFG y muestra los resultados del reactor
(volumen, tiempo de retención, producción de metano y biogás, purga de fango).

La función acepta cualquier dato de entrada, no solo los del TFG:

```python
from reactor_ic import reactor_anaerobio_ic
r = reactor_anaerobio_ic(Q=3000, S0=3.2)   # otro caudal y otra DQO
print(r["V_util_m3"], r["Q_biogas_Nm3_d"])
```

```
python src/daf.py
```

Calcula el DAF con los datos del TFG y muestra sus 14 resultados (caudal de diseño, área, ancho, largo, volumen, altura, sólidos separados, aire, fango flotante, caudal clarificado y concentraciones de salida).


```
python src/sedimentador.py
```

Calcula el sedimentador primario con los datos del TFG y muestra sus 16 resultados (áreas, diámetro por unidad, volumen, TRH, fango producido, caudales de fango y de salida y concentraciones de salida).


```
python comparar_tfg.py
```

Compara los resultados del modelo con los valores del TFG.

```
python escenarios_TFG.py
```

Calcula escenarios que están recogidos en un Excel, guarda un gráfico y un Excel de resultados en `resultados/`.


```
python escenarios_sedimentador.py
```

Calcula seis escenarios del sedimentador (de una a cuatro unidades en paralelo y dos alturas de lámina de agua), y guarda una tabla en Excel y un gráfico en `resultados/`.


```
python cadena_daf_sedimentador.py
```

Conecta el DAF con el sedimentador: la salida del DAF es la entrada del sedimentador. Con los datos del TFG reproduce los resultados del sedimentador.

## Tests

```
python tests/test_reactor_ic.py
```

Los tests del reactor comprueban cuatro cosas:

- **Caso de referencia:** reproduce los resultados del TFG (volumen, biogás y purga).
- **Comportamiento físico:** al duplicar el caudal, el volumen se duplica y el TRH no cambia (TRH = S0/COV); al duplicar la altura, la sección se reduce a la mitad.
- **Coherencia interna:** el caudal de biogás es coherente con el de metano y la riqueza de CH4.
- **Entradas inválidas:** los datos imposibles (caudales negativos, eficiencias mayores que 1) se rechazan.

```
python tests/test_daf.py
```

Los tests del DAF comprueban:

- **Caso de referencia:** reproduce los valores de la especificación.
- **Proporcionalidad:** al duplicar el caudal se duplican el área, el volumen y los caudales de fango y aire, y no cambian la altura ni las concentraciones de salida.
- **Coherencia:** caudal clarificado + fango = caudal de diseño, y ancho × largo = área.
- **Entradas inválidas:** caudales, densidades o rendimientos imposibles se rechazan.
```
python tests/test_sedimentador.py
```

Los tests del sedimentador comprueban:

- **Caso de referencia:** reproduce los valores de la especificación y, con tolerancia, los redondeos del TFG.
- **Dos unidades:** el área total, el volumen y el TRH no cambian; el diámetro de cada unidad se divide entre √2.
- **Límite del TRH:** con 1.8 m de altura no cumple el mínimo de 2 h; con 1.9 m sí.
- **Balance de caudal:** caudal de salida más caudal de fango es igual al caudal de entrada.
- **Sin eliminación:** con rendimientos nulos, las concentraciones de salida son las de entrada.
- **Entradas inválidas:** los datos imposibles se rechazan.


```
python tests/test_cadena.py
```


Comprueba que:

- la cadena DAF → sedimentador reproduce los resultados del caso del TFG;
- al duplicar el caudal de entrada, el área, el volumen, el fango y el caudal de salida se duplican, el diámetro se multiplica por √2 y el TRH y las concentraciones no cambian.


## Metodología

Cada módulo se desarrolla en cuatro pasos:

1. **Especificación:** ecuaciones, supuestos y casos de prueba extraídos del TFG (por ejemplo, [`docs/especificacion_daf.md`](docs/especificacion_daf.md) y [`docs/especificacion_sedimentador.md`](docs/especificacion_sedimentador.md)).
2. **Borrador con IA:** el código se genera a partir de esa especificación (ver `docs/`).
3. **Revisión y validación:** el código se revisa línea a línea y se valida con tests propios.
4. **Documentación:** se publica el módulo con su especificación y sus tests.

## Validación frente al TFG

### Reactor IC

El script `comparar_tfg.py` compara los resultados del modelo en Python del reactor IC con los resultados de mi TFG.
Se considera que un resultado coincide si el error relativo es menor que 0.1 %.

Resultado: todos coinciden salvo la velocidad ascensional (TFG: 1,48 m/h; modelo: 1,49 m/h, error del 0,68 %). El valor exacto es 1,488 m/h: el TFG lo recoge truncado en lugar de redondeado, así que la diferencia es un error de redondeo del TFG y no del modelo.

### DAF

La especificación está en [`docs/especificacion_daf.md`](docs/especificacion_daf.md). Al validarlo frente al TFG aparecieron dos discrepancias, documentadas allí:

- El exponente de la ecuación de sólidos separados está impreso como 10⁻⁵; el resultado del TFG (14 700 kg SS/d) solo sale con 10⁻³.
- El caudal de aire del TFG (882 m³/d) resulta de multiplicar por la densidad en vez de dividir; el valor correcto es 612,5 m³/d.


### Sedimentador

La especificación está en [`docs/especificacion_sedimentador.md`](docs/especificacion_sedimentador.md). Al validar el módulo con el TFG y su hoja de cálculo se han documentado estas discrepancias:

- El texto del TFG indica una DQO de entrada de 6400 mg/L y una DBO₅ de salida de 1050 mg/L; la hoja de cálculo usa 8000 y 2000 mg/L, y el módulo sigue la hoja. El 1050 coincide con el SST de entrada, probablemente un error de copia.
- El TFG fija un diámetro de 18 m. El módulo lo calcula desde la velocidad ascensional de diseño (0.922 m/h) y obtiene 18.003 m, una diferencia de redondeo del 0.03 % en el área.

**Mejora de diseño respecto al TFG:** el módulo dimensiona el sedimentador desde la velocidad ascensional de diseño y admite varias unidades en paralelo (`n_unidades`), mientras que el TFG fija un único sedimentador de 18 m. Con `n_unidades = 1` reproduce el TFG.


## Análisis de escenarios

El script `escenarios_TFG.py` lee los casos de `datos/escenarios.xlsx` y calcula, para cada uno, el volumen del reactor, el TRH, la velocidad ascensional y el caudal de biogás.
El escenario «Error eta» no es válido a propósito: se introduce η = 82 en lugar de 0,82, un valor fuera del rango 0–1, y el modelo lo rechaza.

Conclusiones:
- Con el caudal ±20 %, el volumen del reactor y el biogás cambian en la misma proporción, mientras que el TRH y la velocidad ascensional no cambian.
- Con agua más diluida (S0 = 3 kg DQO/m³ en lugar de 5,6), la velocidad ascensional sube de 1,49 a 2,78 m/h, porque v_a = COV·H / (24·S0). Aumenta el riesgo de arrastre de la biomasa fuera del reactor.
- Con una COV más alta (15 en lugar de 10) se obtiene el mismo biogás con un reactor más pequeño (2.076 m³ frente a 3.114 m³), pero la velocidad ascensional sube a 2,23 m/h.

![Biogás por escenarios](docs/biogas_escenarios.png)


### Sedimentador

El script `escenarios_sedimentador.py` compara de una a cuatro unidades en paralelo y dos alturas de lámina de agua (5 y 3 m), y calcula qué ocurre cuando una unidad está parada y las demás reciben todo el caudal.

Conclusiones:

- El volumen total no depende del número de unidades (1272.7 m³ con 5 m de altura): solo se reparte el área. Con 3 m baja a 763.6 m³ y el TRH, a 3.25 h, que sigue cumpliendo el mínimo de 2 h.
- Con una unidad parada, la velocidad ascensional sube a 1.84 m/h con dos unidades, 1.38 con tres y 1.23 con cuatro (la de diseño es 0.922 m/h). Ninguna cumple el límite de 1 m/h del TFG.
- Con una guía de diseño de EE. UU. (máximo de 41 m³/m²·d, es decir, 1.71 m/h a caudal medio; referencia orientativa para aguas urbanas), tres y cuatro unidades cumplen con una parada y dos no.
- La altura no cambia el área ni la velocidad ascensional: número de unidades y altura son decisiones independientes.

![Escenarios del sedimentador](docs/escenarios_sedimentador.png)

## Datos

Todos los datos proceden del TFG (bibliografía y cálculos de diseño propios).