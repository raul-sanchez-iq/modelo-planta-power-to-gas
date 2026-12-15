# Especificación del Sedimentador

Equipo posterior al DAF, encargado de eliminar la mayoría de los sólidos del agua por gravedad.
Esta especificación define qué entra, qué parámetros de diseño se usan, qué sale y con qué ecuaciones, antes de escribir el código (`src/sedimentador.py`).

## Entradas

| Entrada | Variable | Valor del TFG | Unidad | Origen |
|---|---|---|---|---|
| Caudal | `Q_m3_d` | 5632.5 | m³/d | Salida del DAF (`Q_clar_m3_d`) |
| DQO total | `DQO_mg_O2_l` | 8000 | mg O₂/L | Caracterización inicial (el DAF no la elimina) |
| DBO₅ | `DBO5_mg_O2_l` | 2000 | mg O₂/L | Salida del DAF (`DBO5_s_mg_l`) |
| Sólidos en suspensión (SST) | `SST_mg_l` | 1050 | mg/L | Salida del DAF (`SST_s_mg_l`) |
| Aceites y grasas (A&G) | `A_G_mg_l` | 80 | mg/L | Salida del DAF (`AG_s_mg_l`) |
| Nitrógeno total | `N_total_mg_l` | 500 | mg N/L | Caracterización inicial |
| Fósforo total | `P_total_mg_l` | 80 | mg P/L | Caracterización inicial |
| pH | `pH` | 7.5 | – | Caracterización inicial |

## Parámetros de diseño

| Parámetro | Variable | Valor por defecto | Unidad | Origen |
|---|---|---|---|---|
| Velocidad ascensional de diseño | `Vasc_diseno_m_h` | 0.922 | m/h (m³/(m²·h)) | TFG (texto) |
| Altura útil de la lámina de agua | `H_m` | 5 | m | TFG |
| Número de unidades en paralelo | `n_unidades` | 1 | - | Mejora de diseño (el TFG usa 1) |
| Rendimiento de eliminación de SST | `R_SST` | 0.6 | fracción | TFG |
| Rendimiento de eliminación de DQO | `R_DQO` | 0.3 | fracción | Excel (8000 → 5600) |
| Rendimiento de eliminación de DBO₅ | `R_DBO5` | 0 | fracción | Excel (no se elimina) |
| Sequedad del fango de purga | `sequedad_fango` | 0.05 | fracción en masa | TFG (5 %) |
| Densidad del agua | `rho_agua_kg_m3` | 1000 | kg/m³ | TFG (equivale a 50 kg/m³ de fango) |
| TRH mínimo | `TRH_min_h` | 2 | h | TFG |

## Salidas y ecuaciones

### Geometría y comprobación

| Salida | Variable | Ecuación | Caso TFG |
|---|---|---|---|
| Caudal horario | `Q_h` (auxiliar) | Q_h = Q / 24 | 234.6875 m³/h |
| Área total | `Area_total_m2` | A_total = Q_h / Vasc_diseno | 254.54 m² |
| Área por unidad | `Area_unidad_m2` | A_unidad = A_total / n_unidades | 254.54 m² |
| Diámetro por unidad | `D_unidad_m` | D = √(4 · A_unidad / π) | 18.003 m |
| Volumen total | `Volumen_total_m3` | V = A_total · H | 1272.7 m³ |
| TRH | `TRH_h` | TRH = V / Q_h | 5.42 h |
| Cumple TRH mínimo | `cumple_TRH` | TRH >= TRH_min_h | True |

### Fango primario y caudales

| Salida | Variable | Ecuación | Caso TFG |
|---|---|---|---|
| Producción de fango | `Pf1_kg_SS_d` | Pf1 = Q · SST · R_SST / 1000 | 3548.475 kg SS/d |
| Caudal de fango | `Q_fango_m3_d` | Q_fango = Pf1 / (sequedad_fango · rho_agua) | 70.9695 m³/d |
| Caudal de salida | `Q_salida_m3_d` | Q_salida = Q − Q_fango | 5561.5305 m³/d |

### Concentraciones de salida

| Salida | Variable | Ecuación | Caso TFG |
|---|---|---|---|
| SST | `SST_s_mg_l` | SST · (1 − R_SST) | 420 mg/L |
| DQO | `DQO_s_mg_l` | DQO · (1 − R_DQO) | 5600 mg O₂/L |
| DBO₅ | `DBO5_s_mg_l` | DBO₅ · (1 − R_DBO5) | 2000 mg O₂/L |
| A&G | `AG_s_mg_l` | Igual que la entrada | 80 mg/L |
| N, P, pH | `Nt_s_mg_l`, `Ft_s_mg_l`, `pH_s` | Igual que la entrada | 500, 80, 7.5 |

## Casos no válidos

El módulo devuelve `None` si se cumple alguna de estas condiciones:

- Caudal Q ≤ 0
- Velocidad ascensional de diseño ≤ 0
- Altura H ≤ 0
- `n_unidades` < 1 o no es un número entero
- TRH mínimo < 0
- Densidad del agua ≤ 0
- Algún rendimiento (`R_SST`, `R_DQO`, `R_DBO5`) fuera del intervalo [0, 1]
- Sequedad del fango fuera del intervalo (0, 1]
- Alguna concentración negativa (SST, DQO, DBO₅, A&G, N, P)
- pH fuera del intervalo [0, 14]

Un diseño que no cumple el TRH mínimo **no** es un caso no válido: el módulo lo calcula y devuelve `cumple_TRH = False`.

## Discrepancias con el TFG

| Nº | Dato | Texto del TFG | Excel del TFG | Este módulo | Comentario |
|---|---|---|---|---|---|
| 1 | DQO de entrada | 6400 mg O₂/L | 8000 mg O₂/L | 8000 | El DAF no elimina DQO. El texto implicaría R_DQO = 12.5 %; el Excel usa 30 % (8000 → 5600). La salida (5600) coincide |
| 2 | DBO₅ de entrada | 2130.5 mg O₂/L | 2000 mg O₂/L | 2000 | Coincide con la salida del DAF (4000 · 0.5). El valor 2130.5 no aparece en ninguna hoja del Excel |
| 3 | DBO₅ de salida | 1050 mg O₂/L (Tabla 3) | 2000 mg O₂/L (`B66 = B35`) | 2000 | El texto coincide con el SST de entrada (1050), probablemente copiado por error. El sedimentador no elimina DBO₅ (R_DBO5 = 0) |
| 4 | Dimensionado | Parte de V_asc = 0.922 m/h y obtiene D | Fija D = 18 m; V_asc es solo comprobación | Parte de V_asc | Mejora de diseño. El área 254.47 m² del TFG es π·9²; la V_asc real con D = 18 m es 0.9223 m/h |
| 5 | Área, diámetro y volumen | 254.47 m², 18 m, 1272.35 m³ | Ídem | 254.54 m², 18.003 m, 1272.7 m³ | Diferencia de redondeo (0.03 %). Los tests usan tolerancia |
| 6 | Cálculo de Q, V_asc y TRH en el Excel | - | `B44 = G34` apunta a una celda vacía: Q = 0, V_asc = 0, TRH = `#DIV/0!` | Calculados correctamente | Los valores válidos son los del texto (234.69 m³/h; 0.922 m/h; 5.42 h) |
| 7 | Longitud de vertedero | - | `B52 = Q/25` rotulada «m³/h/m» pero devuelve una longitud (9.4 m) | No se calcula | Dato fuera del alcance del módulo |
| 8 | Concentraciones de salida | R aplicado a la concentración de entrada (SST 420 mg/L) | Ídem | Ídem | Simplificación del TFG. Con balance de masa sobre el caudal de salida el SST sería ≈ 425 mg/L |
| 9 | A&G, N, P, pH | Sin cambio | Sin cambio | Sin cambio | Supuesto: el sedimentador no los modifica |

## Mejoras de diseño respecto al TFG

| Aspecto | TFG | Este módulo | Motivo |
|---|---|---|---|
| Número de unidades | 1 sedimentador de 18 m | Parámetro `n_unidades` (por defecto 1) | Permite estudiar varias unidades en paralelo (redundancia) sin cambiar el código |
| Dimensionado | Diámetro fijado en 18 m (Excel) | El diámetro se calcula desde la velocidad ascensional de diseño | La V_asc es el criterio de diseño; el diámetro es una consecuencia |
| Comprobaciones | Solo en el texto | `cumple_TRH` devuelto por el módulo | Verifica automáticamente el TRH mínimo |

Con `n_unidades = 1` el módulo reproduce los resultados del TFG salvo diferencias de redondeo.

## Escenarios previstos

- `n_unidades = 2`: dos sedimentadores en paralelo con el mismo caudal total.
- `H_m = 3`: menor altura de lámina de agua (TRH = 3.25 h, cumple el mínimo).

## Limitaciones del modelo

- Los rendimientos (`R_SST`, `R_DQO`, `R_DBO5`) son constantes: no dependen de la altura, del TRH ni del número de unidades.
- Las concentraciones de salida se calculan sobre la concentración de entrada (criterio del TFG), no con balance de masa sobre el caudal de salida.
- El sedimentador no modifica A&G, N, P ni pH.