"""Modelo del DAF (flotación por aire disuelto) de la planta Power-to-Gas.

Calcula el dimensionamiento del equipo (área, ancho, largo, volumen, altura),
la producción de fango flotante, el aire necesario y las concentraciones de
salida a partir de los datos de entrada y los parámetros de diseño del TFG.
La DQO, el nitrógeno, el fósforo y el pH no se modifican en el DAF: se reciben
y se devuelven sin cambios para que la salida sea la entrada completa de la
etapa siguiente.
Las ecuaciones están en docs/especificacion_daf.md.
"""

import math


def daf(
    # --- Datos del agua de entrada ---
    Q_m3_d=5000,  # caudal nominal (m3/d)
    DBO5_mg_O2_l=4000,  # DBO5 (mg O2/L)
    SST_mg_l=3500,  # sólidos en suspensión totales (mg/L)
    A_G_mg_l=800,  # aceites y grasas (mg/L)
    DQO_mg_O2_l=8000,  # DQO (mg O2/L), no se modifica en el DAF
    N_total_mg_l=500,  # nitrógeno total (mg/L), no se modifica en el DAF
    P_total_mg_l=80,  # fósforo total (mg/L), no se modifica en el DAF
    pH=7.5,  # pH, no se modifica en el DAF
    # --- Parámetros de diseño ---
    factor_seguridad=0.2,  # margen sobre el caudal nominal (fracción)
    HC_m3_m2h=5,  # carga hidráulica de operación (m3/(m2*h))
    TRH_min=40,  # tiempo de retención hidráulico (min)
    relacion_largo_ancho=2,  # largo / ancho
    R_SST=0.7,  # eliminación de SST (fracción)
    R_DBO5=0.5,  # eliminación de DBO5 (fracción)
    R_A_G=0.9,  # eliminación de aceites y grasas (fracción)
    Aire_Solidos=0.05,  # relación aire/sólidos (kg aire/kg SS)
    rho_aire_kg_m3=1.2,  # densidad del aire (kg/m3)
    rho_agua_kg_m3=1000,  # densidad del agua (kg/m3)
    materia_seca=0.04,  # sequedad del fango flotante (fracción)
):
    """Calcula el DAF y devuelve un diccionario con los resultados.

    Devuelve None si algún dato de entrada no es válido.
    """
    # ---------- 1. Validación de los datos ----------
    # Deben ser mayores que 0.
    deben_ser_positivos = (
        Q_m3_d,
        HC_m3_m2h,
        TRH_min,
        relacion_largo_ancho,
        Aire_Solidos,
        rho_aire_kg_m3,
        rho_agua_kg_m3,
    )
    for valor in deben_ser_positivos:
        if valor <= 0:
            return None

    # No pueden ser negativos.
    no_negativos = (
        factor_seguridad,
        DBO5_mg_O2_l,
        SST_mg_l,
        A_G_mg_l,
        DQO_mg_O2_l,
        N_total_mg_l,
        P_total_mg_l,
    )
    for valor in no_negativos:
        if valor < 0:
            return None

    # Fracciones entre 0 y 1 (los rendimientos pueden ser 0).
    for fraccion in (R_SST, R_DBO5, R_A_G):
        if not 0 <= fraccion <= 1:
            return None

    # La materia seca divide en el cálculo del fango: no puede ser 0.
    if not 0 < materia_seca <= 1:
        return None

    # El pH está entre 0 y 14.
    if not 0 <= pH <= 14:
        return None

    # ---------- 2. Dimensionamiento del equipo ----------
    Q_d_m3_d = Q_m3_d * (1 + factor_seguridad)  # caudal de diseño
    Q_d_m3_h = Q_d_m3_d / 24  # el mismo caudal en m3/h

    Area_m2 = Q_d_m3_h / HC_m3_m2h
    Ancho_m = math.sqrt(Area_m2 / relacion_largo_ancho)
    Largo_m = relacion_largo_ancho * Ancho_m
    Volumen_m3 = Q_d_m3_h * (TRH_min / 60)  # caudal (m3/h) x tiempo (h)
    Altura_m = Volumen_m3 / Area_m2

    # ---------- 3. Fango, aire y agua clarificada ----------
    # mg/L equivale a g/m3, y el 1e-3 pasa de gramos a kilogramos.
    Pf1_kg_SST_d = Q_d_m3_d * SST_mg_l * R_SST * 1e-3  # sólidos separados
    m_aire_kg_d = Aire_Solidos * Pf1_kg_SST_d
    Q_aire_m3_d = m_aire_kg_d / rho_aire_kg_m3
    Q_flot_m3_d = Pf1_kg_SST_d / (materia_seca * rho_agua_kg_m3)
    Qclar_m3_d = Q_d_m3_d - Q_flot_m3_d

    # ---------- 4. Concentraciones a la salida ----------
    # Se aplica el rendimiento a la concentración de entrada (criterio del TFG).
    SST_s_mg_l = SST_mg_l * (1 - R_SST)
    DBO5_s_mg_l = DBO5_mg_O2_l * (1 - R_DBO5)
    AG_s_mg_l = A_G_mg_l * (1 - R_A_G)

    return {
        "Q_d_m3_d": Q_d_m3_d,
        "Area_m2": Area_m2,
        "Ancho_m": Ancho_m,
        "Largo_m": Largo_m,
        "Volumen_m3": Volumen_m3,
        "Altura_m": Altura_m,
        "Pf1_kg_SST_d": Pf1_kg_SST_d,
        "m_aire_kg_d": m_aire_kg_d,
        "Q_aire_m3_d": Q_aire_m3_d,
        "Q_flot_m3_d": Q_flot_m3_d,
        "Q_clar_m3_d": Qclar_m3_d,
        "SST_s_mg_l": SST_s_mg_l,
        "DBO5_s_mg_l": DBO5_s_mg_l,
        "AG_s_mg_l": AG_s_mg_l,
        # El DAF no modifica estos cuatro: pasan sin cambios.
        "DQO_s_mg_l": DQO_mg_O2_l,
        "Nt_s_mg_l": N_total_mg_l,
        "Ft_s_mg_l": P_total_mg_l,
        "pH_s": pH,
    }


if __name__ == "__main__":
    # Solo se ejecuta al lanzar este archivo directamente, no al importarlo.
    resultados = daf()
    for nombre, valor in resultados.items():
        print(f"{nombre}: {valor:.2f}")