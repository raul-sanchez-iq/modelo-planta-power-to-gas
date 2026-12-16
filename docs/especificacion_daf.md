# Especificación del DAF (flotación por aire disuelto)

Primer equipo de la línea de agua de la planta Power-to-Gas del TFG. Esta especificación define qué entra, qué parámetros de diseño se usan, qué sale y con qué ecuaciones, antes de escribir el código (`src/daf.py`).

## Entradas

| Variable | Nombre en el código | Valor del TFG | Unidad |
|---|---|---|---|
| Caudal nominal (Q) | Q_m3_d | 5000 | m³/d |
| DQO total | DQO_mg_O2_l | 8000 | mg O₂/L |
| DBO₅ | DBO5_mg_O2_l | 4000 | mg O₂/L |
| Sólidos en suspensión (SST) | SST_mg_l | 3500 | mg/L |
| Aceites y grasas (A&G) | A_G_mg_l | 800 | mg/L |
| Nitrógeno total | N_total_mg_l | 500 | mg N/L |
| Fósforo total | P_total_mg_l | 80 | mg P/L |
| pH | pH | 7.5 | – |

## Parámetros de diseño

| Parámetro | Valor | Unidad |
|---|---|---|
| Factor de seguridad | 0,2 | fracción |
| Carga hidráulica de operación (HC) | 5 | m³/(m²·h) |
| Tiempo de retención hidráulico (TRH) | 40 | min |
| Relación largo/ancho | 2 | – |
| Eliminación de SST | 0,70 | fracción |
| Eliminación de DBO₅ | 0,50 | fracción |
| Eliminación de A&G | 0,90 | fracción |
| Relación aire/sólidos (A/S) | 0,05 | kg aire/kg SS |
| Densidad del aire | 1,2 | kg/m³ |
| Densidad del agua | 1000 | kg/m³ |
| Materia seca del flotante | 0,04 | fracción |

## Salidas y ecuaciones

Todas las ecuaciones usan el caudal de diseño (Q_d), no el nominal. Los rendimientos y la materia seca se introducen como fracciones.

| # | Salida | Ecuación | Unidad | Resultado con datos del TFG |
|---|---|---|---|---|
| 0 | Caudal de diseño | `Q_d = Q · (1 + factor)` | m³/d | 6000 |
| 1 | Área | `A = (Q_d / 24) / HC` | m² | 50 |
| 2 | Ancho | `ancho = √(A / 2)` | m | 5 |
| 3 | Largo | `largo = 2 · ancho` | m | 10 |
| 4 | Volumen | `V = (Q_d / 24) · (TRH / 60)` | m³ | 166,7 |
| 5 | Altura | `h = V / A` | m | 3,33 |
| 6 | Sólidos separados (Pf1) | `Pf1 = Q_d · SST · R_SST · 10⁻³` | kg SS/d | 14 700 |
| 7 | Masa de aire | `m_aire = (A/S) · Pf1` | kg aire/d | 735 |
| 8 | Caudal de aire | `Q_aire = m_aire / ρ_aire` | m³/d | 612,5 |
| 9 | Caudal de fango flotante | `Q_flot = Pf1 / (materia_seca · ρ_agua)` | m³/d | 367,5 |
| 10 | Caudal clarificado | `Q_clar = Q_d − Q_flot` | m³/d | 5632,5 |
| 11 | SST a la salida | `SST_s = SST · (1 − R_SST)` | mg/L | 1050 |
| 12 | DBO₅ a la salida | `DBO_s = DBO · (1 − R_DBO)` | mg/L | 2000 |
| 13 | A&G a la salida | `AG_s = AG · (1 − R_AG)` | mg/L | 80 |
| 14 | DQO a la salida | `DQO_s = DQO` | mg O₂/L | 8000 |
| 15 | Nitrógeno total a la salida | `N_s = N` | mg N/L | 500 |
| 16 | Fósforo total a la salida | `P_s = P` | mg P/L | 80 |
| 17 | pH a la salida | `pH_s = pH` | – | 7.5 |

Nota sobre las concentraciones de salida (11 a 13): se aplica el rendimiento directamente a la concentración de entrada, que es el criterio del TFG. Es una aproximación: si se hiciera un balance de masas sobre el caudal clarificado, las concentraciones serían algo mayores (por ejemplo, SST ≈ 1118 mg/L).
Nota sobre las salidas 14 a 17: el DAF no modifica la DQO, el nitrógeno, el fósforo ni el pH, así que se reciben y se devuelven sin cambios. Se incluyen en la salida para que el diccionario del DAF contenga todo lo que necesita la etapa siguiente (el sedimentador).

## Casos no válidos

La función devuelve `None` si:

- el caudal, la carga hidráulica, el TRH, la relación largo/ancho, la relación A/S o las densidades son menores o iguales que 0;
- el factor de seguridad es negativo;
- algún rendimiento (SST, DBO₅ o A&G) está fuera del intervalo de 0 a 1;
- la materia seca es menor o igual que 0 o mayor que 1 (con 0 dividiría en el cálculo del fango flotante);
- alguna concentración de entrada (DBO₅, SST, A&G, DQO, nitrógeno o fósforo) es negativa;
- el pH está fuera del intervalo de 0 a 14.

## Discrepancias con el TFG

- **Ecuación 5 del TFG (sólidos separados):** el exponente impreso es 10⁻⁵, pero con los datos del propio TFG (6000 m³/d, 3500 mg/L, 70 %) el resultado que da el TFG, 14 700 kg SS/d, solo sale con 10⁻³. Se usa 10⁻³ (conversión de g/d a kg/d).
- **Ecuación 6 del TFG (caudal de aire):** el TFG da 882 m³/d, que resulta de multiplicar 735 kg/d por la densidad del aire (1,2 kg/m³). La ecuación correcta divide: 735 / 1,2 = 612,5 m³/d. Los tests comprueban 612,5; el valor del TFG queda como discrepancia documentada.
- **DQO de entrada:** se usa 8000 mg O₂/L, el valor de la hoja de cálculo del TFG. El texto del TFG da 6400 mg O₂/L en la etapa siguiente (sedimentador); la discrepancia está documentada en `especificacion_sedimentador.md`.