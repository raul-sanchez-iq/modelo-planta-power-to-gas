import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

raiz = Path(__file__).parent
(raiz / "resultados").mkdir(exist_ok=True)
sys.path.insert(0, str(raiz / "src"))
from sedimentador import sedimentador  # noqa: E402

Q = 5632.5  # m3/d, salida del DAF

# Velocidad ascensional = caudal / área en planta (m/h = m3/(m2·h)).
# Con una unidad parada, las demás reciben todo el caudal y la velocidad sube.
LIMITE_VASC_TFG = 1  # m/h, criterio de diseño del TFG (0.922 m/h de diseño)
# Guía de diseño de EE. UU. (Mississippi): máximo de 41 m3/(m2·d) a caudal
# medio en decantadores primarios; 41 / 24 = 1.71 m/h. Referencia orientativa
# para aguas urbanas: contrastar con bibliografía para agua de matadero.
LIMITE_VASC_GUIA = 41 / 24  # m/h

escenarios = [
    {"nombre": "Base (TFG)", "n_unidades": 1, "H_m": 5},
    {"nombre": "Dos unidades", "n_unidades": 2, "H_m": 5},
    {"nombre": "Tres unidades", "n_unidades": 3, "H_m": 5},
    {"nombre": "Cuatro unidades", "n_unidades": 4, "H_m": 5},
    {"nombre": "Menor altura", "n_unidades": 1, "H_m": 3},
    {"nombre": "Cuatro unidades y menor altura", "n_unidades": 4, "H_m": 3},
]

filas = []
for esc in escenarios:
    r = sedimentador(Q_m3_d=Q, n_unidades=esc["n_unidades"], H_m=esc["H_m"])
    fila = {
        "Escenario": esc["nombre"],
        "n_unidades": esc["n_unidades"],
        "H_m": esc["H_m"],
        "D_unidad_m": r["D_unidad_m"],
        "Area_unidad_m2": r["Area_unidad_m2"],
        "Volumen_total_m3": r["Volumen_total_m3"],
        "TRH_h": r["TRH_h"],
        "cumple_TRH": r["cumple_TRH"],
    }
    if esc["n_unidades"] >= 2:
        # Una unidad parada: las que quedan reparten todo el caudal
        Q_h = Q / 24
        vasc = Q_h / (r["Area_unidad_m2"] * (esc["n_unidades"] - 1))
        fila["Vasc_una_fuera_m_h"] = vasc
        fila["Carga_una_fuera_m3_m2_d"] = vasc * 24
        fila["cumple_una_fuera_TFG"] = vasc <= LIMITE_VASC_TFG
        fila["cumple_una_fuera_guia"] = vasc <= LIMITE_VASC_GUIA
    else:
        fila["Vasc_una_fuera_m_h"] = None
        fila["Carga_una_fuera_m3_m2_d"] = None
        fila["cumple_una_fuera_TFG"] = None
        fila["cumple_una_fuera_guia"] = None
    filas.append(fila)

tabla = pd.DataFrame(filas)
print(tabla.round(3).to_string(index=False))
tabla.to_excel(raiz / "resultados" / "escenarios_sedimentador.xlsx", index=False)

# Gráfico: volumen total y velocidad con una unidad parada
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
nombres = tabla["Escenario"].str.replace(" y ", "\ny ", regex=False)
ax1.bar(nombres, tabla["Volumen_total_m3"])
ax1.set_ylabel("Volumen total (m³)")
ax1.set_title("Volumen total del sedimentador")
ax1.tick_params(axis="x", labelrotation=45)

con_reserva = tabla.dropna(subset=["Vasc_una_fuera_m_h"])
ax2.bar(con_reserva["Escenario"], con_reserva["Vasc_una_fuera_m_h"])
ax2.axhline(
    LIMITE_VASC_TFG, color="red", linestyle="--",
    label=f"Límite del TFG ({LIMITE_VASC_TFG} m/h)",
)
ax2.axhline(
    LIMITE_VASC_GUIA, color="orange", linestyle="--",
    label=f"Guía de diseño (41 m³/m²·d = {LIMITE_VASC_GUIA:.2f} m/h)",
)
ax2.set_ylabel("Velocidad con una unidad parada (m/h)")
ax2.set_title("Una unidad fuera de servicio")
ax2.tick_params(axis="x", labelrotation=45)
ax2.legend(loc="upper right", fontsize=8)

fig.tight_layout()
fig.savefig(raiz / "resultados" / "escenarios_sedimentador.png", dpi=150)
plt.show()