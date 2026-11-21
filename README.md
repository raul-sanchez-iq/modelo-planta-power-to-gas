# Modelo de planta Power-to-Gas en Python

Modelo en Python de una planta de depuración de aguas residuales de matadero
porcino (5000 m³/d) con valorización del biogás mediante Power-to-Gas, basado
en mi Trabajo de Fin de Grado en Ingeniería Química (Universidad de Valladolid, 2026).

## Módulos

| Módulo | Etapa | Tests | Estado |
|---|---|---|---|
| `src/reactor_ic.py` | Reactor anaerobio de circulación interna (IC) | `tests/test_reactor_ic.py` | ✅ Validado con los resultados del TFG |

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

## Tests

```
python tests/test_reactor_ic.py
```

Los tests comprueban cuatro cosas:

- **Caso de referencia:** reproduce los resultados del TFG (volumen, biogás y purga).
- **Comportamiento físico:** al duplicar el caudal, el volumen se duplica y el TRH no cambia (TRH = S0/COV); al duplicar la altura, la sección se reduce a la mitad.
- **Coherencia interna:** el caudal de biogás es coherente con el de metano y la riqueza de CH4.
- **Entradas inválidas:** los datos imposibles (caudales negativos, eficiencias mayores que 1) se rechazan.

## Metodología

Cada módulo se desarrolla en cuatro pasos:

1. **Especificación:** ecuaciones, supuestos y casos de prueba extraídos del TFG.
2. **Borrador con IA:** el código se genera a partir de esa especificación (ver `docs/`).
3. **Revisión y validación:** el código se revisa línea a línea y se valida con tests propios.
4. **Documentación:** se publica el módulo con su especificación y sus tests.

## Datos

Todos los datos proceden del TFG (bibliografía y cálculos de diseño propios).
