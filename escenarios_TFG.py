import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

raiz = Path(__file__).parent
(raiz / "resultados").mkdir(exist_ok=True)
sys.path.insert(0, str(raiz / "src"))
from reactor_ic import reactor_anaerobio_ic

df=pd.read_excel(raiz/'datos'/'escenarios.xlsx')
filas=[]
for _, fila in df.iterrows():
    entradas=fila[['Q','S0','COV','H','eta']].to_dict()
    resultado=reactor_anaerobio_ic(**entradas)
    if resultado is None:
        print(f"Escenario {fila['escenario']} no válido")
        continue
    resultado['escenario']=fila['escenario']
    filas.append(resultado)
tabla=pd.DataFrame(filas)
tabla=tabla.set_index('escenario')
print(tabla[['V_util_m3', 'TRH_d', 'v_a_m_h', 'Q_biogas_Nm3_d']])
plt.bar(tabla.index,tabla['Q_biogas_Nm3_d'])
plt.title('Caudal de biogás por escenario')
plt.ylabel('Caudal de biogás (Nm³/d)')
plt.xticks(rotation=45)
plt.savefig(raiz/'resultados'/'biogas_escenarios.png',dpi=150,bbox_inches='tight')
plt.show()
tabla.to_excel(raiz/'resultados'/'escenarios_resultados.xlsx')


