import math
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'src'))
from reactor_ic import reactor_anaerobio_ic
def test_caso_tfg():
    #reproduce la tabla 4 del TFG
    r=reactor_anaerobio_ic()
    assert math.isclose(r['V_util_m3'],3114.46, abs_tol=0.01)
    assert math.isclose(r['Q_biogas_Nm3_d'],12769.27, abs_tol=0.01)
    assert math.isclose(r['V_f_m3_d'],42.56,abs_tol=0.01)
def test_duplicar_caudal():
    #Si se duplica Q, V_util se duplica y TRH no cambia
    base=reactor_anaerobio_ic()
    doble=reactor_anaerobio_ic(Q=2*5561.53)
    assert math.isclose(doble['V_util_m3'],2*base['V_util_m3'],abs_tol=0.02)
    assert math.isclose(doble['TRH_d'],base['TRH_d'],abs_tol=0.01)
def test_duplicar_altura():
    base=reactor_anaerobio_ic()
    altura=reactor_anaerobio_ic(H=40)
    assert math.isclose(altura['A_teor_m2'],base['A_teor_m2']/2,abs_tol=0.01)
    assert math.isclose(altura['v_a_m_h'],2*base['v_a_m_h'],abs_tol=0.01)
def test_eliminacion_total():
    #eta=1
    base=reactor_anaerobio_ic()
    total=reactor_anaerobio_ic(eta=1)
    assert math.isclose(total['dm_DQO_kg_d'],base['m_DQO_kg_d'],abs_tol=0.01)
def test_coherencia_biogas():
    base=reactor_anaerobio_ic()
    assert math.isclose(base['Q_biogas_Nm3_d']*0.7,base['Q_CH4_Nm3_d'],abs_tol=0.01)
def test_entradas_invalidas():
    assert reactor_anaerobio_ic(Q=-1) is None
    assert reactor_anaerobio_ic(COV=0) is None
    assert reactor_anaerobio_ic(eta=82) is None
    assert reactor_anaerobio_ic(y_CH4=0) is None
if __name__=='__main__':
    test_caso_tfg()
    test_duplicar_caudal()
    test_duplicar_altura()
    test_eliminacion_total()
    test_coherencia_biogas()
    test_entradas_invalidas()
    print('Todos los test superados. ')



