import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from daf import daf  # noqa: E402
from sedimentador import sedimentador  # noqa: E402


def cadena(Q_m3_d=5000):
    """Pasa la salida del DAF al sedimentador y devuelve los resultados de este."""
    salida_daf = daf(Q_m3_d=Q_m3_d)
    entrada = {
        "Q_m3_d": salida_daf["Q_clar_m3_d"],
        "DQO_mg_O2_l": salida_daf["DQO_s_mg_l"],
        "DBO5_mg_O2_l": salida_daf["DBO5_s_mg_l"],
        "SST_mg_l": salida_daf["SST_s_mg_l"],
        "A_G_mg_l": salida_daf["AG_s_mg_l"],
        "N_total_mg_l": salida_daf["Nt_s_mg_l"],
        "P_total_mg_l": salida_daf["Ft_s_mg_l"],
        "pH": salida_daf["pH_s"],
    }
    return sedimentador(**entrada)


def test_cadena_reproduce_tfg():
    r = cadena()
    esperados = {
            "Area_total_m2": 254.54,
            "Area_unidad_m2": 254.54,
            "D_unidad_m": 18.003,
            "Volumen_total_m3": 1272.7,
            "TRH_h": 5.42,
            "Pf1_kg_SS_d": 3548.475,
            "Q_fango_m3_d": 70.9695,
            "Q_salida_m3_d": 5561.5305,
            "SST_s_mg_l": 420,
            "DQO_s_mg_l": 5600,
            "DBO5_s_mg_l": 2000,
            "AG_s_mg_l": 80,
            "Nt_s_mg_l": 500,
            "Ft_s_mg_l": 80,
            "pH_s": 7.5,
        }
    for clave, valor in esperados.items():
        assert math.isclose(r[clave], valor, abs_tol=0.01), clave
    assert r["cumple_TRH"] is True 


def test_cadena_duplicar_caudal():
    base = cadena()
    doble = cadena(Q_m3_d=2 * 5000)
    se_duplican = [
    "Area_total_m2",
    "Area_unidad_m2",
    "Volumen_total_m3",
    "Pf1_kg_SS_d",
    "Q_fango_m3_d",
    "Q_salida_m3_d",
    ]  
    no_cambian = [
    "TRH_h",
    "SST_s_mg_l",
    "DQO_s_mg_l",
    "DBO5_s_mg_l",
    "AG_s_mg_l",
    "Nt_s_mg_l",
    "Ft_s_mg_l",
    "pH_s",
    ]  
    for clave in se_duplican:
        assert math.isclose(doble[clave], 2 * base[clave], abs_tol=0.01), clave
    for clave in no_cambian:
        assert math.isclose(doble[clave], base[clave], abs_tol=0.01), clave
    assert math.isclose(doble["D_unidad_m"], math.sqrt(2) * base["D_unidad_m"], abs_tol=0.01)
if __name__ == "__main__":
    test_cadena_reproduce_tfg()
    test_cadena_duplicar_caudal()
    print("Todos los tests superados.")