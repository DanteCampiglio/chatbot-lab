import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta

# --- Datos sintéticos ---

np.random.seed(7)

start = datetime(2025, 1, 1)
days_hist = 365
dates_hist = [start + timedelta(days=i) for i in range(days_hist)]

trend = np.linspace(110, 140, days_hist)
seasonal = 20 * np.sin(np.linspace(0, 2 * np.pi, days_hist))
weekly = 15 * np.sin(np.linspace(0, 2 * np.pi * 52, days_hist))
noise = np.random.normal(0, 6, days_hist)
consumo = trend + seasonal + weekly + noise
consumo = np.clip(consumo, 50, 200)

df_hist = pd.DataFrame({"fecha": pd.to_datetime(dates_hist), "consumo": consumo})

# Forecast 30 días
days_fcast = 30
dates_fcast = [dates_hist[-1] + timedelta(days=i + 1) for i in range(days_fcast)]
base = consumo[-1]
fcast_vals = base + np.linspace(0, 8, days_fcast) + np.random.normal(0, 5, days_fcast)
fcast_upper = fcast_vals + 15
fcast_lower = fcast_vals - 15

df_fcast = pd.DataFrame({
    "fecha": pd.to_datetime(dates_fcast),
    "forecast": fcast_vals,
    "upper": fcast_upper,
    "lower": fcast_lower,
})

MESES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4,
    "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
    "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
}

# --- Lógica rule-based ---

def responder(pregunta: str) -> str:
    q = pregunta.lower()

    if any(k in q for k in ["máximo", "maximo", "max", "mayor", "más alto", "mas alto", "pico"]):
        idx = df_hist["consumo"].idxmax()
        row = df_hist.loc[idx]
        return (
            f"El consumo máximo fue **{row['consumo']:.1f} kWh** "
            f"el **{row['fecha'].strftime('%d/%m/%Y')}**."
        )

    if any(k in q for k in ["mínimo", "minimo", "min", "menor", "más bajo", "mas bajo"]):
        idx = df_hist["consumo"].idxmin()
        row = df_hist.loc[idx]
        return (
            f"El consumo mínimo fue **{row['consumo']:.1f} kWh** "
            f"el **{row['fecha'].strftime('%d/%m/%Y')}**."
        )

    if any(k in q for k in ["promedio", "media", "average", "mean"]):
        avg = df_hist["consumo"].mean()
        return f"El consumo promedio diario en 2025 fue **{avg:.1f} kWh**."

    if any(k in q for k in ["último", "ultimo", "actual", "hoy", "cierre", "ahora"]):
        row = df_hist.iloc[-1]
        return (
            f"El último consumo registrado fue **{row['consumo']:.1f} kWh** "
            f"el **{row['fecha'].strftime('%d/%m/%Y')}**."
        )

    if any(k in q for k in ["total", "acumulado", "suma", "anual"]):
        total = df_hist["consumo"].sum()
        return f"El consumo total acumulado en el período es **{total:,.0f} kWh**."

    if any(k in q for k in ["forecast", "predicción", "prediccion", "futuro", "proyección", "proyeccion"]):
        f_ini = df_fcast.iloc[0]
        f_fin = df_fcast.iloc[-1]
        avg_f = df_fcast["forecast"].mean()
        return (
            f"El forecast cubre del **{f_ini['fecha'].strftime('%d/%m/%Y')}** "
            f"al **{f_fin['fecha'].strftime('%d/%m/%Y')}**.\n\n"
            f"- Inicio proyectado: **{f_ini['forecast']:.1f} kWh**\n"
            f"- Final proyectado: **{f_fin['forecast']:.1f} kWh**\n"
            f"- Promedio forecast: **{avg_f:.1f} kWh/día**\n"
            f"- Banda de confianza: ±15 kWh aprox."
        )

    if any(k in q for k in ["tendencia", "trend", "subiendo", "bajando", "dirección", "direccion"]):
        inicio = df_hist.iloc[0]["consumo"]
        fin = df_hist.iloc[-1]["consumo"]
        diff = fin - inicio
        direction = "creciente 📈" if diff > 0 else "decreciente 📉"
        return (
            f"La tendencia del período es **{direction}**. "
            f"El consumo pasó de **{inicio:.1f}** a **{fin:.1f} kWh** "
            f"({'+' if diff >= 0 else ''}{diff:.1f} kWh de variación)."
        )

    for nombre_mes, num_mes in MESES.items():
        if nombre_mes in q:
            df_mes = df_hist[df_hist["fecha"].dt.month == num_mes]
            if df_mes.empty:
                return f"No tengo datos para **{nombre_mes}**."
            avg = df_mes["consumo"].mean()
            mx = df_mes["consumo"].max()
            mn = df_mes["consumo"].min()
            total = df_mes["consumo"].sum()
            return (
                f"Consumo en **{nombre_mes.capitalize()}**:\n\n"
                f"- Promedio diario: **{avg:.1f} kWh**\n"
                f"- Máximo: **{mx:.1f} kWh**\n"
                f"- Mínimo: **{mn:.1f} kWh**\n"
                f"- Total del mes: **{total:,.0f} kWh**"
            )

    if any(k in q for k in ["ayuda", "help", "qué puedo", "que puedo", "preguntas", "opciones"]):
        return (
            "Podés preguntarme cosas como:\n\n"
            "- ¿Cuál fue el consumo **máximo**?\n"
            "- ¿Cuál fue el consumo **mínimo**?\n"
            "- ¿Cuál es el **promedio** diario?\n"
            "- ¿Cuál es el consumo **total**?\n"
            "- ¿Cuál fue el **último** registro?\n"
            "- ¿Cómo está la **tendencia**?\n"
            "- ¿Qué dice el **forecast**?\n"
            "- ¿Cómo estuvo **marzo**? (o cualquier mes)"
        )

    return (
        "No entendí la pregunta. Probá con: máximo, mínimo, promedio, total, "
        "tendencia, forecast, último registro, o el nombre de un mes. "
        "También podés escribir **ayuda**."
    )


# --- UI ---

st.set_page_config(page_title="Consumo Laboratorio", page_icon="⚡", layout="wide")
st.title("⚡ Consumo Eléctrico — Laboratorio")

col_grafico, col_chat = st.columns([2, 1])

with col_grafico:
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df_hist["fecha"], y=df_hist["consumo"],
        name="Histórico", line=dict(color="#1976D2", width=1.5)
    ))

    fig.add_trace(go.Scatter(
        x=df_fcast["fecha"], y=df_fcast["upper"],
        line=dict(width=0), showlegend=False
    ))
    fig.add_trace(go.Scatter(
        x=df_fcast["fecha"], y=df_fcast["lower"],
        fill="tonexty", fillcolor="rgba(255,152,0,0.2)",
        line=dict(width=0), name="Banda forecast"
    ))
    fig.add_trace(go.Scatter(
        x=df_fcast["fecha"], y=df_fcast["forecast"],
        name="Forecast", line=dict(color="#FF9800", width=2, dash="dash")
    ))

    fig.update_layout(
        title="Consumo diario (kWh) — 2025 + Forecast",
        xaxis_title="Fecha",
        yaxis_title="kWh",
        legend=dict(orientation="h", y=-0.2),
        margin=dict(l=0, r=0, t=40, b=0),
    )

    st.plotly_chart(fig, use_container_width=True)

with col_chat:
    st.subheader("💬 Chatbot")

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Hola! Soy el asistente de consumo eléctrico del laboratorio. "
                           "Escribí **ayuda** para ver qué puedo responder.",
            }
        ]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Escribí tu pregunta..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        respuesta = responder(prompt)
        st.session_state.messages.append({"role": "assistant", "content": respuesta})
        with st.chat_message("assistant"):
            st.markdown(respuesta)
