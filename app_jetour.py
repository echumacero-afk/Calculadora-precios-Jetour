
import pandas as pd
import numpy as np
import streamlit as st

st.set_page_config(page_title="Jetour Calculadora", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_parquet("jetour_clean_df.parquet")
    return df

df = load_data()

st.title("Calculadora Jetour")
st.caption("Selecciona un modelo e ingresa un descuento para ver precio final y márgenes.")

# Helper formatting

def fmt_money(val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return ""
    try:
        return "$" + format(float(val), ",.2f")
    except Exception:
        return ""

def fmt_pct(val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return ""
    try:
        return format(float(val) * 100, ",.2f") + "%"
    except Exception:
        return ""

# Column name resilience (handles small naming variations)

def pick_col(candidates):
    for c in candidates:
        if c in df.columns:
            return c
    return None

col_modelo = pick_col(["Modelo", "MODELO"])
col_motor = pick_col(["Motor", "MOTOR"])
col_transm = pick_col(["Transmisión", "Transmision", "TRANSMISIÓN", "TRANSMISION"])
col_precio_dealer = pick_col(["Precio Dealer", "PRECIO DEALER"])
col_precio_lista_1 = pick_col(["Precio de lista_1", "Precio de lista", "PRECIO LISTA 1", "Precio de lista.1"])
col_precio_cierre = pick_col(["Precio de cierre", "PRECIO CIERRE"])
col_ganancia = pick_col(["GANANCIA INTER", "Ganancia inter", "GANANCIA"])
col_margen_1 = pick_col(["Margen %_1", "Margen %", "MARGEN 1", "MARGEN %"])

# Coerce numeric columns
for c in [col_precio_dealer, col_precio_lista_1, col_precio_cierre, col_ganancia, col_margen_1]:
    if c is not None:
        df[c] = pd.to_numeric(df[c], errors="coerce")

model_options = sorted([m for m in df[col_modelo].dropna().unique().tolist()]) if col_modelo else []

left, right = st.columns([1, 1])

with left:
    modelo_sel = st.selectbox("Modelo", model_options)
    dcto_val = st.number_input("DCTO (USD)", min_value=0.0, value=0.0, step=50.0)

if not col_modelo or not modelo_sel:
    st.stop()

row = df.loc[df[col_modelo] == modelo_sel].iloc[0]

# Base values
motor_val = row[col_motor] if col_motor else None
transm_val = row[col_transm] if col_transm else None
precio_dealer_val = row[col_precio_dealer] if col_precio_dealer else np.nan
precio_lista_1_val = row[col_precio_lista_1] if col_precio_lista_1 else np.nan
precio_cierre_val = row[col_precio_cierre] if col_precio_cierre else np.nan
margen_1_val = row[col_margen_1] if col_margen_1 else np.nan
ganancia_val = row[col_ganancia] if col_ganancia else np.nan

# Calculations (assumption aligned with prior notebook)
precio_final_val = precio_cierre_val - dcto_val if pd.notna(precio_cierre_val) else np.nan
margen_2_usd_val = ganancia_val - dcto_val if pd.notna(ganancia_val) else np.nan
margen_final_pct_val = (margen_2_usd_val / precio_final_val) if (pd.notna(margen_2_usd_val) and pd.notna(precio_final_val) and precio_final_val != 0) else np.nan

with right:
    st.subheader("Valores base")
    st.markdown("""
    **MOTOR**  
    {motor}

    **TRANSMISIÓN**  
    {transm}

    **PRECIO DEALER**  
    {pdealer}

    **PRECIO LISTA 1**  
    {plista}

    **PRECIO CIERRE**  
    {pcierre}

    **GANANCIA INTER**  
    {ginter}

    **MARGEN 1**  
    {m1}
    """.format(
        motor="" if motor_val is None or (isinstance(motor_val, float) and np.isnan(motor_val)) else str(motor_val),
        transm="" if transm_val is None or (isinstance(transm_val, float) and np.isnan(transm_val)) else str(transm_val),
        pdealer=fmt_money(precio_dealer_val),
        plista=fmt_money(precio_lista_1_val),
        pcierre=fmt_money(precio_cierre_val),
        ginter=fmt_money(ganancia_val),
        m1=fmt_pct(margen_1_val)
    ))

st.divider()

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("PRECIO FINAL", fmt_money(precio_final_val))
with c2:
    st.metric("MARGEN 2 (USD)", fmt_money(margen_2_usd_val))
with c3:
    st.metric("MARGEN FINAL (%)", fmt_pct(margen_final_pct_val))

st.caption("Fórmulas: precio_final = precio_cierre - DCTO; margen_2_usd = ganancia_inter - DCTO; margen_final_pct = margen_2_usd / precio_final")
