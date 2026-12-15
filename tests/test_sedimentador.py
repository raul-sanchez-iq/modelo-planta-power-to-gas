import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from sedimentador import sedimentador


def test_caso_tfg():
    r = sedimentador()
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


def test_redondeo_frente_al_tfg():
    # El TFG imprime 254.47 m2, 18 m y 1272.35 m3 (redondeo de D = 18 m)
    r = sedimentador()
    assert math.isclose(r["Area_total_m2"], 254.47, abs_tol=0.1)
    assert math.isclose(r["D_unidad_m"], 18, abs_tol=0.01)
    assert math.isclose(r["Volumen_total_m3"], 1272.35, abs_tol=0.5)


def test_dos_unidades():
    base = sedimentador()
    dos = sedimentador(n_unidades=2)
    assert math.isclose(dos["Area_total_m2"], base["Area_total_m2"])
    assert math.isclose(dos["Volumen_total_m3"], base["Volumen_total_m3"])
    assert math.isclose(dos["TRH_h"], base["TRH_h"])
    assert math.isclose(dos["Area_unidad_m2"], base["Area_total_m2"] / 2)
    assert math.isclose(dos["D_unidad_m"], base["D_unidad_m"] / math.sqrt(2))


def test_limite_TRH():
    assert sedimentador(H_m=1.8)["cumple_TRH"] is False
    assert sedimentador(H_m=1.9)["cumple_TRH"] is True


def test_balance_caudal():
    r = sedimentador()
    assert math.isclose(r["Q_salida_m3_d"] + r["Q_fango_m3_d"], 5632.5)


def test_sin_eliminacion():
    r = sedimentador(R_SST=0, R_DQO=0, R_DBO5=0)
    assert r["Pf1_kg_SS_d"] == 0
    assert r["Q_fango_m3_d"] == 0
    assert math.isclose(r["Q_salida_m3_d"], 5632.5)
    assert math.isclose(r["SST_s_mg_l"], 1050)
    assert math.isclose(r["DQO_s_mg_l"], 8000)
    assert math.isclose(r["DBO5_s_mg_l"], 2000)


def test_entradas_invalidas():
    casos = [
        {"Q_m3_d": 0},
        {"Vasc_diseno_m_h": 0},
        {"H_m": -1},
        {"n_unidades": 0},
        {"n_unidades": 2.5},
        {"TRH_min_h": -1},
        {"rho_agua_kg_m3": 0},
        {"R_SST": 1.2},
        {"R_DQO": -0.1},
        {"R_DBO5": 2},
        {"sequedad_fango": 0},
        {"sequedad_fango": 1.5},
        {"SST_mg_l": -1},
        {"pH": 15},
    ]
    for caso in casos:
        assert sedimentador(**caso) is None, caso


if __name__ == "__main__":
    test_caso_tfg()
    test_redondeo_frente_al_tfg()
    test_dos_unidades()
    test_limite_TRH()
    test_balance_caudal()
    test_sin_eliminacion()
    test_entradas_invalidas()
    print("Todos los tests superados.")