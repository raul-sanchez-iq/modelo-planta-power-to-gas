
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0,str(Path(__file__).parent/'src'))  # raíz/src
from reactor_ic import reactor_anaerobio_ic
tfg={"m_DQO_kg_d": 31144.57, "V_util_m3": 3114.46, "TRH_d": 0.56,
        "A_teor_m2": 155.72, "v_a_m_h": 1.48, "dm_DQO_kg_d": 25538.55,
        "Q_CH4_Nm3_d": 8938.49, "Q_biogas_Nm3_d": 12769.27,
        "P_x_kg_d": 1276.9, "V_f_m3_d": 42.56,}
modelo=reactor_anaerobio_ic()
df=pd.DataFrame({'TFG':tfg,'Modelo':modelo})
print(df)
df['Dif_%']=(df['Modelo']-df['TFG']).abs()/df['TFG']*100
print(df.round(3))
df_no_validos=df[(df['Dif_%']>0.1)]
if len(df_no_validos)==0:
    print('Modelo valido frente al TFG')
else:
    print(f'{len(df_no_validos)} resultados superan el 0.1%: ')
    print(df_no_validos.round(3))
