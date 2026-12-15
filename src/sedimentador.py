import math


def sedimentador(
    Q_m3_d=5632.5,
    DQO_mg_O2_l=8000,
    DBO5_mg_O2_l=2000,
    SST_mg_l=1050,
    A_G_mg_l=80,
    N_total_mg_l=500,
    P_total_mg_l=80,
    pH=7.5,
    Vasc_diseno_m_h=0.922,
    H_m=5,
    n_unidades=1,
    R_SST=0.6,
    R_DQO=0.3,
    R_DBO5=0,
    sequedad_fango=0.05,
    rho_agua_kg_m3=1000,
    TRH_min_h=2,
):
    """
    Dimensiona un sedimentador primario y calcula fangos y salida.

    El área se calcula desde la velocidad ascensional de diseño y se reparte
    entre `n_unidades` iguales en paralelo. Los rendimientos son constantes.

    Entradas (del DAF y de la caracterización inicial):
    Q_m3_d: caudal de entrada (m3/d).
    DQO_mg_O2_l, DBO5_mg_O2_l, SST_mg_l, A_G_mg_l: concentraciones (mg/L).
    N_total_mg_l, P_total_mg_l: nitrógeno y fósforo totales (mg/L).
    pH: pH del agua de entrada.
    Parámetros de diseño:
    Vasc_diseno_m_h: velocidad ascensional de diseño (m/h).
    H_m: altura útil de la lámina de agua (m).
    n_unidades: número de unidades en paralelo (entero >= 1).
    R_SST, R_DQO, R_DBO5: rendimientos de eliminación (fracción 0-1).
    sequedad_fango: fracción en masa de sólidos del fango purgado.
    rho_agua_kg_m3: densidad del agua (kg/m3).
    TRH_min_h: tiempo de retención hidráulico mínimo (h).

    Devuelve:
    Un diccionario con geometría, TRH, fango y concentraciones de salida,     o None si alguna entrada no es válida.
    """

    # --- Validación de entradas ---
    estrictamente_positivos = [Q_m3_d, Vasc_diseno_m_h, H_m, rho_agua_kg_m3]
    no_negativos = [
        DQO_mg_O2_l,
        DBO5_mg_O2_l,
        SST_mg_l,
        A_G_mg_l,
        N_total_mg_l,
        P_total_mg_l,
        TRH_min_h,
    ]
    rendimientos = [R_SST, R_DQO, R_DBO5]

    if (
        any(x <= 0 for x in estrictamente_positivos)
        or any(x < 0 for x in no_negativos)
        or any(not 0 <= r <= 1 for r in rendimientos)
        or not 0 < sequedad_fango <= 1
        or not 0 <= pH <= 14
        or not isinstance(n_unidades, int)
        or n_unidades < 1
    ):
        return None

    # --- Geometría y comprobación del TRH ---
    Q_h = Q_m3_d / 24
    Area_total_m2 = Q_h / Vasc_diseno_m_h
    Area_unidad_m2 = Area_total_m2 / n_unidades
    D_unidad_m = math.sqrt(4 * Area_unidad_m2 / math.pi)
    Volumen_total_m3 = Area_total_m2 * H_m
    TRH_h = Volumen_total_m3 / Q_h
    cumple_TRH = TRH_h >= TRH_min_h
    # --- Fango primario y caudales ---
    Pf1_kg_SS_d = Q_m3_d * SST_mg_l * R_SST / 1000
    Q_fango_m3_d = Pf1_kg_SS_d / (sequedad_fango * rho_agua_kg_m3)
    Q_salida_m3_d = Q_m3_d - Q_fango_m3_d

    # --- Concentraciones de salida ---
    SST_s_mg_l = SST_mg_l * (1 - R_SST)
    DQO_s_mg_l = DQO_mg_O2_l * (1 - R_DQO)
    DBO5_s_mg_l = DBO5_mg_O2_l * (1 - R_DBO5)

    return {
        "Area_total_m2": Area_total_m2,
        "Area_unidad_m2": Area_unidad_m2,
        "D_unidad_m": D_unidad_m,
        "Volumen_total_m3": Volumen_total_m3,
        "TRH_h": TRH_h,
        "cumple_TRH": cumple_TRH,
        "Pf1_kg_SS_d": Pf1_kg_SS_d,
        "Q_fango_m3_d": Q_fango_m3_d,
        "Q_salida_m3_d": Q_salida_m3_d,
        "SST_s_mg_l": SST_s_mg_l,
        "DQO_s_mg_l": DQO_s_mg_l,
        "DBO5_s_mg_l": DBO5_s_mg_l,
        "AG_s_mg_l": A_G_mg_l,
        "Nt_s_mg_l": N_total_mg_l,
        "Ft_s_mg_l": P_total_mg_l,
        "pH_s": pH,
    }


if __name__ == "__main__":
    resultados = sedimentador()
    for clave, valor in resultados.items():
        print(f"{clave}: {valor}")
