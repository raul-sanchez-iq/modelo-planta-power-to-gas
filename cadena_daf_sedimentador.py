"""Conecta el DAF con el sedimentador: la salida del primero es la entrada del segundo."""

import sys
from pathlib import Path

raiz = Path(__file__).resolve().parent
sys.path.insert(0, str(raiz / "src"))
from daf import daf  # noqa: E402
from sedimentador import sedimentador  # noqa: E402

salida_daf = daf()

# Cada clave es una entrada del sedimentador; cada valor, la salida del DAF que le corresponde.
entrada_sedimentador = {
    "Q_m3_d": salida_daf["Q_clar_m3_d"],
    "DQO_mg_O2_l": salida_daf["DQO_s_mg_l"],
    "DBO5_mg_O2_l": salida_daf["DBO5_s_mg_l"],
    "SST_mg_l": salida_daf["SST_s_mg_l"],
    "A_G_mg_l": salida_daf["AG_s_mg_l"],
    "N_total_mg_l": salida_daf["Nt_s_mg_l"],
    "P_total_mg_l": salida_daf["Ft_s_mg_l"],
    "pH": salida_daf["pH_s"],
}

salida_sedimentador = sedimentador(**entrada_sedimentador)

for nombre, valor in salida_sedimentador.items():
    print(f"{nombre}: {valor}")