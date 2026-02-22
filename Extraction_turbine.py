from pyXSteam.XSteam import XSteam

def get_h_s_at_P_T(steam_table, P, T):
    """Get enthalpy and entropy at given Pressure (bar) and Temperature (C)."""
    h = steam_table.h_pt(P, T)
    s = steam_table.s_pt(P, T)
    return h, s

def get_state_from_P_s(steam_table, P, s_target):
    """Get state enthalpy at Pressure (bar) and Entropy (kJ/kgK)."""
    h_s = steam_table.h_ps(P, s_target)
    return h_s

def calculate_turbine_expansion(steam_table, P1, h1, s1, P_out, efficiency):
    """Calculate exit enthalpy for a turbine expansion with efficiency."""
    h_isentropic = steam_table.h_ps(P_out, s1)
    h_actual = h1 - efficiency * (h1 - h_isentropic)
    return h_actual

def run_analysis():
    st = XSteam(XSteam.UNIT_SYSTEM_MKS)  # bar, degC, kJ/kg
    
    # State 1: Inlet
    P1 = 11.0 # bar
    T1 = 560.0 # degC
    h1, s1 = get_h_s_at_P_T(st, P1, T1)
    
    # State 5: Condenser (assuming 0.04 bar)
    P5 = 0.04 # bar
    h5_actual = calculate_turbine_expansion(st, P1, h1, s1, P5, 0.90)
    
    # Condensing Work (Full expansion)
    # W_cond = h1 - h5_actual
    
    output = []
    output.append("# Pass-out Turbine Analysis Results\n")
    output.append(f"State 1: P={P1} bar, T={T1} °C, h={h1:.2f} kJ/kg, s={s1:.2f} kJ/kgK\n")
    output.append(f"State 5 (Condenser): P={P5} bar, h={h5_actual:.2f} kJ/kg\n")
    output.append("\n---\n")
    
    # Scheme (a): Single Bleed at 100 °C
    T_a = 100.0 # degC
    Pa = st.psat_t(T_a) # Saturation pressure at 100C
    ha_actual = calculate_turbine_expansion(st, P1, h1, s1, Pa, 0.90)
    hf_a = st.hL_t(T_a) # Saturated liquid enthalpy at 100C
    
    Q_a = 100000.0 # 100 MW in kW
    m_a = Q_a / (ha_actual - hf_a) # kg/s
    
    # Work lost in Scheme (a)
    W_lost_a = m_a * (ha_actual - h5_actual)
    phi_a = Q_a / W_lost_a
    
    output.append("## Scheme (a): Single bleed points at 100 °C\n")
    output.append(f"- Bleed pressure: {Pa:.4f} bar\n")
    output.append(f"- Bleed Enthalpy: {ha_actual:.2f} kJ/kg\n")
    output.append(f"- Mass flow bleed: {m_a:.4f} kg/s\n")
    output.append(f"- Work lost: {W_lost_a:.2f} kW\n")
    output.append(f"- Thermal Advantage (phi): {phi_a:.4f}\n")
    output.append("\n---\n")

    # Scheme (b): Two Bleeds at 100 °C and 75 °C
    T_b1 = 100.0
    T_b2 = 75.0
    Pb1 = st.psat_t(T_b1)
    Pb2 = st.psat_t(T_b2)
    
    hb1_actual = calculate_turbine_expansion(st, P1, h1, s1, Pb1, 0.90)
    hb2_actual = calculate_turbine_expansion(st, P1, h1, s1, Pb2, 0.90)
    
    hf_b1 = st.hL_t(T_b1)
    hf_b2 = st.hL_t(T_b2)
    
    Q_b1 = 50000.0 # 50 MW
    Q_b2 = 50000.0 # 50 MW
    
    m_b1 = Q_b1 / (hb1_actual - hf_b1)
    m_b2 = Q_b2 / (hb2_actual - hf_b2)
    
    W_lost_b1 = m_b1 * (hb1_actual - h5_actual)
    W_lost_b2 = m_b2 * (hb2_actual - h5_actual)
    W_lost_total_b = W_lost_b1 + W_lost_b2
    Q_total = Q_b1 + Q_b2
    phi_b = Q_total / W_lost_total_b
    
    output.append("## Scheme (b): Two bleed points at 100 °C and 75 °C\n")
    output.append(f"- Bleed 1 (100C): P={Pb1:.4f} bar, m={m_b1:.4f} kg/s\n")
    output.append(f"- Bleed 2 (75C): P={Pb2:.4f} bar, m={m_b2:.4f} kg/s\n")
    output.append(f"- Total Work lost: {W_lost_total_b:.2f} kW\n")
    output.append(f"- Thermal Advantage (phi): {phi_b:.4f}\n")

    with open("results_summary.md", "w", encoding="utf-8") as f:
        f.writelines(output)
    print("Results written to results_summary.md")


if __name__ == "__main__":
    run_analysis()
