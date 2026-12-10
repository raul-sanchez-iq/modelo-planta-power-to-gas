import math
import sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'src'))
from daf import daf
def test_caso_tfg():
   r = daf()
   esperados = {
        "Q_d_m3_d": 6000,
        "Area_m2": 50,
        "Ancho_m": 5,
        "Largo_m": 10,
        "Volumen_m3": 166.67,
        "Altura_m": 3.33,
        "Pf1_kg_SST_d": 14700,
        "m_aire_kg_d": 735,
        "Q_aire_m3_d": 612.5,
        "Q_flot_m3_d": 367.5,
        "Q_clar_m3_d": 5632.5,
        "SST_s_mg_l": 1050,
        "DBO5_s_mg_l": 2000,
        "AG_s_mg_l": 80,
    }
   for clave, valor in esperados.items():
        assert math.isclose(r[clave], valor, abs_tol=0.01), clave
def test_entradas_invalidas():
    casos_no_validos=[{"Q_m3_d":-1},{"R_SST":1.5},{"materia_seca":0},{"rho_aire_kg_m3":0},{"SST_mg_l":-1.5}]
    for valor in casos_no_validos:
       assert daf(**valor) is None
def test_duplicar_caudal():
    base=daf()
    doble=daf(Q_m3_d=2*5000)
    se_duplican=["Q_d_m3_d","Area_m2","Volumen_m3","Pf1_kg_SST_d","m_aire_kg_d","Q_aire_m3_d","Q_flot_m3_d","Q_clar_m3_d"]
    for valor in se_duplican:
        assert math.isclose(doble[valor],2*base[valor],abs_tol=0.01),valor
    no_cambian=["Altura_m","SST_s_mg_l","DBO5_s_mg_l","AG_s_mg_l"]
    for valor in no_cambian:
        assert math.isclose(doble[valor],base[valor],abs_tol=0.01),valor
def test_relacion_largo_ancho():
    base=daf()
    variacion=daf(relacion_largo_ancho=3)
    assert math.isclose(base["Area_m2"],variacion["Area_m2"],abs_tol=0.01)
    assert math.isclose(variacion["Largo_m"], 3 * variacion["Ancho_m"], abs_tol=0.01)
    assert math.isclose(variacion["Ancho_m"] * variacion["Largo_m"], variacion["Area_m2"], abs_tol=0.01)
def test_sin_eliminacion():
    # Con R_SST = 0 no se separan sólidos
    r = daf(R_SST=0)
    for clave in ("Pf1_kg_SST_d", "m_aire_kg_d", "Q_flot_m3_d"):
        assert math.isclose(r[clave], 0, abs_tol=0.01), clave
    assert math.isclose(r["Q_clar_m3_d"], r["Q_d_m3_d"], abs_tol=0.01)
    assert math.isclose(r["SST_s_mg_l"], 3500, abs_tol=0.01)


def test_coherencia():
    r = daf()
    assert math.isclose(r["Q_clar_m3_d"] + r["Q_flot_m3_d"], r["Q_d_m3_d"], abs_tol=0.01)
    assert math.isclose(r["Ancho_m"] * r["Largo_m"], r["Area_m2"], abs_tol=0.01)
    assert math.isclose(r["Area_m2"] * r["Altura_m"], r["Volumen_m3"], abs_tol=0.01)


def test_aire_tfg():
    # El TFG imprime 882 m3/d (multiplicó por la densidad); el correcto es 612,5
    r = daf()
    assert math.isclose(r["Q_aire_m3_d"], 612.5, abs_tol=0.01)
    assert not math.isclose(r["Q_aire_m3_d"], 882, abs_tol=1)
if __name__=="__main__":
   test_caso_tfg()
   test_duplicar_caudal()
   test_relacion_largo_ancho()
   test_sin_eliminacion()
   test_coherencia()
   test_aire_tfg()
   test_entradas_invalidas()
   print("Todos los tests superados")
