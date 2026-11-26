import io
import math
import zipfile
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage

st.set_page_config(
    page_title="Solar Lab – Integral Insights",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="auto",
)

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
TEAM = [
    "Sara Gáfaro Salamanca",
    "Leidy Stephania Delgado Galvis",
    "Angel David Carrascal Claro",
    "Samuel David Jaimes Estrada",
]
TEACHERS = ["Ing. Doris Barrera", "Ing. Wilson Castellanos"]

TEXT = {
    "es": {
        "subtitle": "Laboratorio de modelación y análisis de energía solar",
        "course": "INGENIERÍA MULTIMEDIA  /  CÁLCULO INTEGRAL",
        "nav": ["Resumen", "Mediciones", "Cálculo integral", "Hipótesis", "Historial", "Informes", "Manual de usuario"],
        "model": "Parámetros del modelo",
        "panels": "Número de paneles",
        "peak": "Potencia máxima por panel",
        "start": "Hora inicial",
        "end": "Hora final",
        "analyze": "🔎 Analizar parámetros",
        "analysis_hint": "Los cambios se aplican a las gráficas y conclusiones al pulsar Analizar.",
        "analysis_updated": "Análisis actualizado con los parámetros seleccionados.",
        "intro": "Explora el comportamiento de la potencia solar, calcula la energía acumulada mediante integrales y contrasta el modelo con mediciones experimentales.",
        "power": "Potencia máxima total",
        "energy": "Energía estimada",
        "average": "Potencia promedio",
        "period": "Intervalo analizado",
        "curve_title": "Curva de potencia estimada",
        "curve_desc": "Modelo cuadrático de referencia para una jornada solar. Ajusta los parámetros desde el panel lateral.",
        "scenario": "Comparación de escenarios",
        "scenario_desc": "Observa cómo cambia la energía acumulada cuando la potencia máxima varía.",
        "scenario_name": "Escenario",
        "scenario_power": "Potencia máxima (W)",
        "scenario_energy": "Energía (kWh)",
        "measurement_title": "Mediciones experimentales",
        "measurement_desc": "Carga un archivo CSV para contrastar el modelo con datos registrados. Se requieren las columnas hora y potencia_w.",
        "template": "Descargar plantilla CSV",
        "upload": "Seleccionar archivo CSV",
        "quality": "Resumen de calidad de datos",
        "valid": "Registros válidos",
        "incomplete": "Filas incompletas",
        "duplicates": "Horas duplicadas",
        "negative": "Potencias negativas",
        "outliers": "Posibles atípicos",
        "score": "Indicador orientativo",
        "measured_energy": "Energía integrada desde las mediciones",
        "curve_fit": "Ajuste cuadrático de las mediciones",
        "r2": "Coeficiente de determinación R²",
        "measurement_curve": "Potencia medida y curva ajustada",
        "no_measurements": "Todavía no hay mediciones cargadas. Usa la plantilla o sube tu propio CSV.",
        "integral_title": "Análisis mediante cálculo integral",
        "integral_desc": "La energía acumulada corresponde al área bajo la curva de potencia en el intervalo de tiempo seleccionado.",
        "function": "Función de potencia",
        "antiderivative": "Antiderivada",
        "analytic": "Integración analítica",
        "numeric": "Regla del trapecio",
        "difference": "Diferencia absoluta",
        "steps": "Subintervalos de integración",
        "geometry": "Aplicación geométrica",
        "length_panel": "Largo del panel (m)",
        "width_panel": "Ancho del panel (m)",
        "panel_area": "Área total de paneles",
        "radius": "Radio inicial (m)",
        "slope": "Pendiente del radio (m/m)",
        "length": "Longitud (m)",
        "volume": "Volumen del sólido de revolución",
        "hyp_title": "Laboratorio de hipótesis",
        "hyp_desc": "Modifica la potencia máxima para explorar escenarios y comparar su efecto sobre la energía acumulada.",
        "variation": "Variación de potencia máxima",
        "base": "Modelo base",
        "hypothesis": "Hipótesis",
        "save": "Guardar escenario",
        "saved": "Escenario guardado en el historial de esta sesión.",
        "history_title": "Historial de escenarios",
        "history_desc": "Los escenarios guardados se conservan durante esta sesión de la aplicación.",
        "empty_history": "Aún no has guardado escenarios.",
        "clear": "Limpiar historial",
        "report_title": "Informe del laboratorio",
        "report_desc": "Genera un reporte con los parámetros actuales, resultados de integración y datos del proyecto.",
        "pdf": "Descargar informe PDF",
        "csv": "Descargar datos CSV",
        "zip": "Descargar paquete completo ZIP",
        "team": "Equipo de trabajo",
        "institution": "Universidad Simón Bolívar · Ingeniería Multimedia · Cálculo Integral",
        "note": "Nota metodológica",
        "caution": "El modelo de potencia es una aproximación académica. El indicador de calidad es orientativo y no sustituye la calibración de instrumentos. No extrapoles el ajuste cuadrático fuera del intervalo medido.",
        "hour": "Hora",
        "watts": "Potencia (W)",
        "area_note": "El área física de los paneles es una magnitud geométrica y no debe confundirse con el área bajo la curva potencia-tiempo, que representa energía.",
        "invalid_csv": "El CSV debe contener las columnas hora y potencia_w.",
        "invalid_time": "No fue posible interpretar una o más horas. Usa valores decimales (8.5) o formato HH:MM.",
        "negative_warning": "Se encontraron potencias negativas. Revisa las mediciones; no se integraron datos con valores negativos.",
        "need_rows": "Se necesitan al menos dos horas distintas con potencia numérica no negativa.",
        "quality_note": "La puntuación resume faltantes, duplicados y posibles atípicos; úsala como señal de revisión, no como certificación.",
        "date": "Fecha",
        "variation_col": "Variación (%)",
        "count_col": "Paneles",
        "energy_col": "Energía (kWh)",
        "interval": "Intervalo",
    },
    "en": {
        "subtitle": "Solar energy modelling and analysis laboratory",
        "course": "MULTIMEDIA ENGINEERING  /  INTEGRAL CALCULUS",
        "nav": ["Overview", "Measurements", "Integral calculus", "Hypotheses", "History", "Reports", "User guide"],
        "model": "Model parameters",
        "panels": "Number of panels",
        "peak": "Maximum power per panel",
        "start": "Start time",
        "end": "End time",
        "analyze": "🔎 Analyze parameters",
        "analysis_hint": "Parameter changes update the charts and conclusions only after you press Analyze.",
        "analysis_updated": "Analysis updated with the selected parameters.",
        "intro": "Explore solar power behaviour, calculate accumulated energy using integrals, and compare the model with experimental measurements.",
        "power": "Total peak power",
        "energy": "Estimated energy",
        "average": "Average power",
        "period": "Analysis interval",
        "curve_title": "Estimated power curve",
        "curve_desc": "Reference quadratic model for a solar day. Adjust the parameters in the sidebar.",
        "scenario": "Scenario comparison",
        "scenario_desc": "See how accumulated energy changes when peak power varies.",
        "scenario_name": "Scenario",
        "scenario_power": "Maximum power (W)",
        "scenario_energy": "Energy (kWh)",
        "measurement_title": "Experimental measurements",
        "measurement_desc": "Upload a CSV file to compare the model with recorded data. Required columns: hora and potencia_w.",
        "template": "Download CSV template",
        "upload": "Choose CSV file",
        "quality": "Data quality overview",
        "valid": "Valid records",
        "incomplete": "Incomplete rows",
        "duplicates": "Duplicate times",
        "negative": "Negative power values",
        "outliers": "Potential outliers",
        "score": "Indicative score",
        "measured_energy": "Energy integrated from measurements",
        "curve_fit": "Quadratic fit of measurements",
        "r2": "Coefficient of determination R²",
        "measurement_curve": "Measured power and fitted curve",
        "no_measurements": "No measurements uploaded yet. Use the template or upload your own CSV.",
        "integral_title": "Integral calculus analysis",
        "integral_desc": "Accumulated energy is the area under the power curve over the selected time interval.",
        "function": "Power function",
        "antiderivative": "Antiderivative",
        "analytic": "Analytical integration",
        "numeric": "Trapezoidal rule",
        "difference": "Absolute difference",
        "steps": "Integration subintervals",
        "geometry": "Geometric application",
        "length_panel": "Panel length (m)",
        "width_panel": "Panel width (m)",
        "panel_area": "Total panel area",
        "radius": "Initial radius (m)",
        "slope": "Radius slope (m/m)",
        "length": "Length (m)",
        "volume": "Volume of revolution",
        "hyp_title": "Hypothesis laboratory",
        "hyp_desc": "Change maximum power to explore scenarios and compare their effect on accumulated energy.",
        "variation": "Maximum power variation",
        "base": "Baseline model",
        "hypothesis": "Hypothesis",
        "save": "Save scenario",
        "saved": "Scenario saved to this session's history.",
        "history_title": "Scenario history",
        "history_desc": "Saved scenarios are kept for the current app session.",
        "empty_history": "You have not saved any scenarios yet.",
        "clear": "Clear history",
        "report_title": "Laboratory report",
        "report_desc": "Generate a report with current parameters, integration results, and project information.",
        "pdf": "Download PDF report",
        "csv": "Download CSV data",
        "zip": "Download complete ZIP package",
        "team": "Project team",
        "institution": "Universidad Simón Bolívar · Multimedia Engineering · Integral Calculus",
        "note": "Methodological note",
        "caution": "The power model is an academic approximation. The quality indicator is indicative and does not replace instrument calibration. Do not extrapolate the quadratic fit beyond the measured interval.",
        "hour": "Hour",
        "watts": "Power (W)",
        "area_note": "The physical panel area is a geometric quantity and must not be confused with the area under the power-time curve, which represents energy.",
        "invalid_csv": "The CSV must contain hora and potencia_w columns.",
        "invalid_time": "One or more times could not be interpreted. Use decimal values (8.5) or HH:MM format.",
        "negative_warning": "Negative power values were found. Review the measurements; negative values were not integrated.",
        "need_rows": "At least two distinct times with numeric, non-negative power values are required.",
        "quality_note": "The score summarizes missing values, duplicates, and potential outliers; use it as a review signal, not as certification.",
        "date": "Date",
        "variation_col": "Variation (%)",
        "count_col": "Panels",
        "energy_col": "Energy (kWh)",
        "interval": "Interval",
    },
}

if "language" not in st.session_state:
    st.session_state.language = "Español (Colombia)"
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False
if "history" not in st.session_state:
    st.session_state.history = []
if "measurements" not in st.session_state:
    st.session_state.measurements = None
if "measurement_quality" not in st.session_state:
    st.session_state.measurement_quality = None
if "page_index" not in st.session_state:
    st.session_state.page_index = 0

def set_language(value):
    st.session_state.language = value

def set_theme(value):
    st.session_state.dark_mode = value

def set_page(index):
    st.session_state.page_index = index

lang = "en" if st.session_state.language == "English (USA)" else "es"
T = TEXT[lang]
dark = st.session_state.dark_mode
if dark:
    C = {
        "bg": "#0B1726", "surface": "#14253A", "surface2": "#1A3049",
        "text": "#EAF2FC", "muted": "#AFC1D5", "line": "#30465E",
        "blue": "#75B8FF", "green": "#55C99A", "accent": "#8ABEFF",
        "plot": "#14253A", "grid": "#3C526B",
    }
else:
    C = {
        "bg": "#F3F6FB", "surface": "#FFFFFF", "surface2": "#EAF1F8",
        "text": "#172D46", "muted": "#60748C", "line": "#D9E3EF",
        "blue": "#1769AA", "green": "#16845D", "accent": "#1C66A8",
        "plot": "#FFFFFF", "grid": "#DDE5EF",
    }

st.markdown(
    f"""
    <style>
    :root {{
      color-scheme: {"dark" if dark else "light"};
      --sl-bg: {C["bg"]}; --sl-surface: {C["surface"]};
      --sl-surface2: {C["surface2"]}; --sl-text: {C["text"]};
      --sl-muted: {C["muted"]}; --sl-line: {C["line"]};
      --sl-blue: {C["blue"]}; --sl-green: {C["green"]};
    }}
    html, body, [data-testid="stAppViewContainer"] {{
      background: var(--sl-bg) !important; color: var(--sl-text) !important;
    }}
    [data-testid="stMain"] > div {{ background: var(--sl-bg) !important; }}
    [data-testid="stMainBlockContainer"] {{
      max-width: 1450px; padding-top: 1.2rem; padding-bottom: 2rem;
    }}
    [data-testid="stSidebar"] > div:first-child {{
      background: var(--sl-surface2) !important;
      border-right: 1px solid var(--sl-line);
    }}
    .stApp, .stApp p, .stApp label, .stApp span, .stApp li,
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp strong,
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span, [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {{
      color: var(--sl-text) !important;
    }}
    .stCaption, [data-testid="stCaptionContainer"], .muted {{
      color: var(--sl-muted) !important;
    }}
    .brandbar {{
      display:flex; align-items:center; justify-content:space-between;
      gap:1.2rem; padding:1.25rem 1.5rem; margin:.25rem 0 1rem 0;
      background:var(--sl-surface); border:1px solid var(--sl-line);
      border-radius:20px; box-shadow:0 8px 28px rgba(20,45,75,.06);
    }}
    .brand-copy {{ flex:1; min-width:0; }}
    .eyebrow {{ color:var(--sl-blue) !important; font-size:.76rem;
      font-weight:800; letter-spacing:.12em; margin-bottom:.35rem; }}
    .brand-title {{ color:var(--sl-text) !important; font-size:clamp(1.55rem,2.5vw,2.25rem);
      line-height:1.12; font-weight:850; margin:0; }}
    .brand-subtitle {{ color:var(--sl-muted) !important; font-size:1rem; margin-top:.5rem; }}
    .brand-tag {{ display:inline-block; margin-top:.75rem; padding:.3rem .65rem;
      border-radius:999px; background:var(--sl-surface2); color:var(--sl-blue) !important;
      font-size:.72rem; font-weight:750; letter-spacing:.04em; }}
    [data-testid="stMetric"] {{
      background:var(--sl-surface) !important; border:1px solid var(--sl-line);
      border-radius:16px; padding:1rem 1.1rem; min-height:112px;
      box-shadow:0 4px 16px rgba(20,45,75,.035);
    }}
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] {{ color:var(--sl-text) !important; }}
    [data-testid="stMetricLabel"] {{ font-size:.82rem; }}
    [data-testid="stMetricValue"] {{ font-weight:800; }}
    .section-kicker {{ color:var(--sl-blue) !important; font-weight:800;
      font-size:.75rem; letter-spacing:.12em; text-transform:uppercase; }}
    .section-title {{ color:var(--sl-text) !important; font-size:1.45rem;
      font-weight:800; margin:.15rem 0 .25rem 0; }}
    .section-desc {{ color:var(--sl-muted) !important; margin:0 0 1rem 0; }}
    .info-card {{ background:var(--sl-surface); border:1px solid var(--sl-line);
      border-radius:16px; padding:1rem 1.15rem; height:100%; }}
    .info-label {{ color:var(--sl-muted) !important; font-size:.78rem;
      font-weight:700; text-transform:uppercase; letter-spacing:.06em; }}
    .info-value {{ color:var(--sl-text) !important; font-size:1.35rem;
      font-weight:800; margin-top:.25rem; }}
    .note-card {{ background:var(--sl-surface2); border-left:4px solid var(--sl-blue);
      border-radius:10px; padding:.9rem 1rem; color:var(--sl-text) !important; }}
    [data-testid="stRadio"] > div {{ gap:.35rem; }}
    [data-testid="stRadio"] label {{ color:var(--sl-text) !important; }}
    div[data-testid="stRadio"] > label {{ display:none; }}
    div.stButton > button, div.stDownloadButton > button {{
      border-radius:10px; font-weight:700; min-height:2.65rem;
    }}
    div.stButton > button[kind="primary"],
    div.stDownloadButton > button[kind="primary"] {{
      background:var(--sl-blue) !important; border-color:var(--sl-blue) !important;
      color:#FFFFFF !important;
    }}
    [data-testid="stDataFrame"], [data-testid="stTable"] {{
      border:1px solid var(--sl-line); border-radius:12px; overflow:hidden;
    }}
    input, textarea, [data-baseweb="select"] > div,
    [data-baseweb="input"] > div, [data-baseweb="textarea"] > div {{
      background:var(--sl-surface) !important;
      color:var(--sl-text) !important;
      border-color:var(--sl-line) !important;
    }}
    [data-baseweb="select"] *, [data-baseweb="input"] *,
    [data-baseweb="textarea"] *, [data-testid="stNumberInput"] button {{
      color:var(--sl-text) !important;
    }}
    [data-testid="stRadio"] div[role="radiogroup"] {{
      display:flex; flex-wrap:wrap; gap:.3rem; padding:.45rem;
      background:var(--sl-surface); border:1px solid var(--sl-line);
      border-radius:14px;
    }}
    [data-testid="stRadio"] div[role="radio"] {{
      padding:.25rem .6rem; border-radius:10px;
    }}
    hr {{ border-color:var(--sl-line) !important; }}
    a {{ color:var(--sl-blue) !important; }}
    .footer {{ color:var(--sl-muted) !important; text-align:center;
      font-size:.78rem; padding:1rem 0 .4rem 0; }}
    @media (max-width: 760px) {{
      .brandbar {{ padding:1rem; }} .brand-title {{ font-size:1.55rem; }}
      [data-testid="stMainBlockContainer"] {{ padding-left:1rem; padding-right:1rem; }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(f"""<style>
/* Solar Lab reference layout */
[data-testid="stSidebar"] > div:first-child {{ background:var(--sl-surface2) !important; }}
[data-testid="stSidebar"] {{ min-width:250px; }}
[data-testid="stSidebar"] button {{
  width:100%; min-height:2.8rem; text-align:left; border-radius:12px !important;
  border:1px solid transparent !important; font-weight:700 !important;
  transition:background .2s ease, transform .2s ease, box-shadow .2s ease !important;
}}
[data-testid="stSidebar"] button:hover {{
  transform:translateX(3px); background:var(--sl-surface) !important;
  border-color:var(--sl-line) !important;
}}
.sl-topbar {{ display:flex; align-items:center; gap:.6rem; min-height:3rem; padding:.2rem 0 .8rem 0; }}
.sl-topbar h2 {{ color:var(--sl-text) !important; font-size:1.3rem; margin:0; font-weight:850; }}
.sl-topbar small {{ color:var(--sl-muted) !important; letter-spacing:.08em; font-size:.7rem; }}
.sl-hero {{
  position:relative; overflow:hidden; min-height:190px; padding:2rem 2.2rem;
  border-radius:20px; margin:.3rem 0 1.25rem 0;
  background-image:linear-gradient(90deg,rgba(8,28,53,.92) 0%,rgba(8,35,62,.78) 42%,rgba(8,35,62,.1) 100%),
  url("https://images.unsplash.com/photo-1756913455114-182d7584ed49?auto=format&fit=crop&fm=jpg&q=82&w=1800");
  background-size:cover; background-position:center 52%;
  box-shadow:0 12px 32px rgba(12,35,65,.15);
  animation:sl-enter .7s ease both;
}}
.sl-hero:after {{
  content:""; position:absolute; width:170px; height:170px; right:8%; top:10%;
  border-radius:50%; background:rgba(255,220,110,.18); filter:blur(16px);
  animation:sl-sun 5s ease-in-out infinite alternate;
}}
.sl-hero-content {{ position:relative; z-index:1; max-width:650px; }}
.sl-hero h1 {{ color:white !important; font-size:clamp(1.8rem,3vw,2.55rem); line-height:1.08; font-weight:850; margin:0 0 .55rem 0; }}
.sl-hero p {{ color:rgba(255,255,255,.93) !important; max-width:610px; font-size:1rem; line-height:1.55; margin:0; }}
.sl-eyebrow {{ color:#B9E5FF !important; font-size:.73rem; font-weight:800; letter-spacing:.15em; margin-bottom:.65rem; }}
[data-testid="stMetric"] {{
  background:var(--sl-surface) !important; border:1px solid var(--sl-line) !important;
  border-radius:16px !important; padding:1rem 1.1rem !important;
  box-shadow:0 5px 16px rgba(18,48,78,.055) !important;
  animation:sl-rise .55s ease both; transition:transform .22s ease, box-shadow .22s ease !important;
}}
[data-testid="stMetric"]:hover {{ transform:translateY(-3px); box-shadow:0 10px 24px rgba(18,48,78,.10) !important; }}
[data-testid="stMetricLabel"], [data-testid="stMetricValue"], [data-testid="stMetricDelta"] {{ color:var(--sl-text) !important; }}
[data-testid="stMetricValue"] {{ font-weight:850 !important; }}
.sl-section-title {{ color:var(--sl-text) !important; font-size:1.3rem; font-weight:850; margin:.2rem 0 .25rem 0; }}
.sl-section-sub {{ color:var(--sl-muted) !important; font-size:.9rem; margin:0 0 .9rem 0; }}
.sl-panel {{ background:var(--sl-surface); border:1px solid var(--sl-line); border-radius:17px; padding:1rem 1.1rem; box-shadow:0 5px 18px rgba(18,48,78,.045); height:100%; animation:sl-rise .6s ease both; }}
.sl-panel h3 {{ color:var(--sl-text) !important; font-size:1.02rem; margin:0 0 .7rem 0; font-weight:800; }}
.sl-conclusion {{ background:var(--sl-surface); border:1px solid var(--sl-line); border-radius:15px; padding:1rem; min-height:118px; box-shadow:0 4px 14px rgba(18,48,78,.04); animation:sl-rise .7s ease both; }}
.sl-conclusion strong {{ color:var(--sl-text) !important; display:block; margin-bottom:.35rem; }}
.sl-conclusion p {{ color:var(--sl-muted) !important; font-size:.88rem; margin:0; line-height:1.45; }}
.sl-index {{ display:inline-flex; width:28px; height:28px; border-radius:50%; align-items:center; justify-content:center; margin-right:.35rem; color:white !important; font-weight:800; background:#2678DC; }}
.sl-feature {{ border:1px solid var(--sl-line); background:var(--sl-surface); padding:.75rem .5rem; border-radius:13px; text-align:center; color:var(--sl-text) !important; font-size:.8rem; font-weight:700; }}
.stButton button, .stDownloadButton button {{ min-height:2.7rem; border-radius:12px !important; font-weight:750 !important; transition:transform .2s ease, box-shadow .2s ease !important; }}
.stButton button:hover, .stDownloadButton button:hover {{ transform:translateY(-2px); box-shadow:0 7px 16px rgba(18,48,78,.12) !important; }}
.sl-footer {{ color:var(--sl-muted) !important; text-align:center; padding:1.2rem 0 .5rem 0; font-size:.78rem; }}
.sl-empty-state {{
  display:flex; align-items:center; gap:.75rem; width:100%; box-sizing:border-box;
  background:var(--sl-surface2) !important; color:var(--sl-text) !important;
  border:1px solid var(--sl-line) !important; border-radius:12px; padding:1rem 1.15rem;
  font-size:.96rem; font-weight:550; line-height:1.5; opacity:1 !important;
}}
.sl-empty-state span {{ color:var(--sl-text) !important; -webkit-text-fill-color:var(--sl-text) !important; opacity:1 !important; }}
.sl-empty-state .sl-empty-icon {{ color:var(--sl-blue) !important; -webkit-text-fill-color:var(--sl-blue) !important; font-size:1.15rem; flex:0 0 auto; }}
.sl-manual-tip {{
  display:flex; align-items:flex-start; gap:.7rem;
  width:100%; box-sizing:border-box;
  padding:1rem 1.15rem;
  margin:.5rem 0 1rem;
  border-radius:12px;
  background:var(--sl-surface2) !important;
  color:var(--sl-text) !important;
  border:1px solid var(--sl-line) !important;
  border-left:4px solid var(--sl-blue) !important;
  font-size:.96rem; line-height:1.55; font-weight:550;
  opacity:1 !important;
}}
.sl-manual-tip span {{
  color:var(--sl-text) !important;
  -webkit-text-fill-color:var(--sl-text) !important;
  opacity:1 !important;
}}
.sl-manual-tip .sl-tip-icon {{
  color:var(--sl-blue) !important;
  -webkit-text-fill-color:var(--sl-blue) !important;
  font-size:1.12rem; flex:0 0 auto;
}}
@keyframes sl-enter {{ from {{ opacity:0; transform:translateY(10px); }} to {{ opacity:1; transform:translateY(0); }} }}
@keyframes sl-rise {{ from {{ opacity:0; transform:translateY(12px); }} to {{ opacity:1; transform:translateY(0); }} }}
@keyframes sl-sun {{ from {{ transform:translateY(2px) scale(.92); opacity:.45; }} to {{ transform:translateY(-10px) scale(1.12); opacity:.9; }} }}
@media(max-width:850px) {{ .sl-hero {{ min-height:210px; padding:1.4rem; background-position:62% center; }} .sl-hero h1 {{ font-size:1.65rem; }} }}

/* High-contrast theme-aware buttons: never inherit low-contrast defaults. */
.stApp div[data-testid="stButton"] > button,
.stApp div[data-testid="stDownloadButton"] > button,
.stApp button[data-testid="stBaseButton-secondary"] {{
  background:var(--sl-surface2) !important;
  color:var(--sl-text) !important;
  -webkit-text-fill-color:var(--sl-text) !important;
  border:1px solid var(--sl-line) !important;
  font-weight:750 !important;
  opacity:1 !important;
}}
.stApp button[data-testid="stBaseButton-secondary"] *,
.stApp button[data-testid="stBaseButton-primary"] *,
.stApp div[data-testid="stButton"] > button *,
.stApp div[data-testid="stDownloadButton"] > button * {{
  color:inherit !important;
  -webkit-text-fill-color:inherit !important;
  opacity:1 !important;
}}
.stApp button[data-testid="stBaseButton-primary"],
.stApp div[data-testid="stButton"] > button[kind="primary"],
.stApp div[data-testid="stDownloadButton"] > button[kind="primary"] {{
  background:{"#3478D4" if dark else "#1769AA"} !important;
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
  border:1px solid {"#3478D4" if dark else "#1769AA"} !important;
  font-weight:800 !important;
}}
.stApp button[data-testid="stBaseButton-primary"]:hover,
.stApp button[data-testid="stBaseButton-secondary"]:hover {{
  filter:brightness(1.06);
}}
/* Keep the banner title white on both themes, above the photographic overlay. */
html body .stApp .sl-hero .sl-hero-content h1 {{
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
  text-shadow:0 2px 10px rgba(0,0,0,.35) !important;
}}
html body .stApp .sl-hero .sl-hero-content p {{
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
  text-shadow:0 1px 5px rgba(0,0,0,.3) !important;
}}
/* Institutional marks share one aligned header row. */
.sl-topbar h2 {{ font-size:1.55rem !important; line-height:1.15; }}
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] {{
  background:var(--sl-surface) !important;
}}
[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {{
  background:{"#3478D4" if dark else "#1769AA"} !important;
  color:#FFFFFF !important;
  -webkit-text-fill-color:#FFFFFF !important;
}}

/* File uploader: use the selected theme instead of Streamlit's fixed pale dropzone. */
.stApp [data-testid="stFileUploader"] section,
.stApp [data-testid="stFileUploaderDropzone"],
.stApp [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {{
  background:var(--sl-surface2) !important;
  background-color:var(--sl-surface2) !important;
  border:1px dashed var(--sl-line) !important;
  color:var(--sl-text) !important;
}}
.stApp [data-testid="stFileUploader"] label,
.stApp [data-testid="stFileUploader"] p,
.stApp [data-testid="stFileUploader"] span,
.stApp [data-testid="stFileUploader"] small,
.stApp [data-testid="stFileUploader"] div {{
  color:var(--sl-text) !important;
  -webkit-text-fill-color:var(--sl-text) !important;
}}
.stApp [data-testid="stFileUploader"] button {{
  background:var(--sl-surface) !important;
  background-color:var(--sl-surface) !important;
  color:var(--sl-text) !important;
  -webkit-text-fill-color:var(--sl-text) !important;
  border:1px solid var(--sl-line) !important;
  opacity:1 !important;
}}
.stApp [data-testid="stFileUploader"] button * {{
  color:inherit !important;
  -webkit-text-fill-color:inherit !important;
  opacity:1 !important;
}}

/* Informational messages, including the empty-history message. */
.stApp [data-testid="stAlert"] {{
  background:var(--sl-surface2) !important;
  background-color:var(--sl-surface2) !important;
  border:1px solid var(--sl-line) !important;
  color:var(--sl-text) !important;
  opacity:1 !important;
}}
.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stAlert"] span,
.stApp [data-testid="stAlert"] div,
.stApp [data-testid="stAlert"] li {{
  color:var(--sl-text) !important;
  -webkit-text-fill-color:var(--sl-text) !important;
  opacity:1 !important;
}}
.stApp [data-testid="stAlert"] svg {{
  color:var(--sl-blue) !important;
  fill:var(--sl-blue) !important;
}}

/* Expanders: themed header and content, especially the mathematical derivation panel. */
.stApp [data-testid="stExpander"] {{
  background:var(--sl-surface) !important;
  background-color:var(--sl-surface) !important;
  border:1px solid var(--sl-line) !important;
  border-radius:12px !important;
  overflow:hidden;
}}
.stApp [data-testid="stExpander"] details,
.stApp [data-testid="stExpander"] summary {{
  background:var(--sl-surface2) !important;
  background-color:var(--sl-surface2) !important;
  color:var(--sl-text) !important;
  -webkit-text-fill-color:var(--sl-text) !important;
}}
.stApp [data-testid="stExpander"] summary p,
.stApp [data-testid="stExpander"] summary span,
.stApp [data-testid="stExpander"] summary svg {{
  color:var(--sl-text) !important;
  fill:var(--sl-text) !important;
  -webkit-text-fill-color:var(--sl-text) !important;
  opacity:1 !important;
}}
.stApp [data-testid="stExpander"] [data-testid="stExpanderDetails"],
.stApp [data-testid="stExpander"] details > div {{
  background:var(--sl-surface) !important;
  background-color:var(--sl-surface) !important;
  color:var(--sl-text) !important;
}}
.stApp [data-testid="stExpander"] [data-testid="stExpanderDetails"] p,
.stApp [data-testid="stExpander"] [data-testid="stExpanderDetails"] span,
.stApp [data-testid="stExpander"] [data-testid="stExpanderDetails"] strong {{
  color:var(--sl-text) !important;
  -webkit-text-fill-color:var(--sl-text) !important;
}}


/* Responsive layout: desktop, tablet and mobile */
img, svg, canvas {{
  max-width:100%;
  height:auto;
}}
[data-testid="stMainBlockContainer"] {{
  width:100% !important;
  box-sizing:border-box !important;
}}
.stApp [data-testid="stHorizontalBlock"] {{
  min-width:0;
}}
.stApp [data-testid="stHorizontalBlock"] > [data-testid="column"] {{
  min-width:0;
}}
[data-testid="stPlotlyChart"], [data-testid="stImage"], [data-testid="stDataFrame"],
[data-testid="stTable"], [data-testid="stMetric"] {{
  max-width:100%;
  box-sizing:border-box;
}}
[data-testid="stDataFrame"] {{
  overflow-x:auto !important;
}}
.sidebar-solar-art {{
  max-width:100%;
  overflow:hidden;
}}
.sidebar-solar-art svg {{
  width:min(190px,76%);
  height:auto;
}}

@media (max-width: 1024px) {{
  [data-testid="stMainBlockContainer"] {{
    max-width:100% !important;
    padding-left:1.15rem !important;
    padding-right:1.15rem !important;
  }}
  .sl-topbar h2 {{
    font-size:clamp(1.15rem,2.2vw,1.5rem) !important;
  }}
  .sl-topbar small {{
    font-size:.62rem !important;
    letter-spacing:.045em !important;
    line-height:1.4 !important;
  }}
  .sl-hero {{
    min-height:175px;
    padding:1.5rem;
    background-position:center;
  }}
  [data-testid="stMetric"] {{
    min-height:98px;
    padding:.85rem !important;
  }}
  .sl-conclusion {{
    min-height:0;
  }}
  .sidebar-solar-art svg {{
    width:min(170px,74%);
  }}
}}

@media (max-width: 768px) {{
  [data-testid="stMainBlockContainer"] {{
    padding-top:.8rem !important;
    padding-left:.9rem !important;
    padding-right:.9rem !important;
  }}
  .stApp [data-testid="stHorizontalBlock"] {{
    display:flex !important;
    flex-wrap:wrap !important;
    align-items:stretch !important;
    gap:.7rem !important;
  }}
  .stApp [data-testid="stHorizontalBlock"] > [data-testid="column"] {{
    flex:1 1 calc(50% - .7rem) !important;
    width:calc(50% - .7rem) !important;
    min-width:0 !important;
    max-width:100% !important;
  }}
  .sl-topbar {{
    min-height:0;
    padding:.35rem 0 .55rem;
  }}
  .sl-topbar h2 {{
    font-size:clamp(1.05rem,3vw,1.4rem) !important;
    overflow-wrap:anywhere;
  }}
  .sl-topbar small {{
    display:block;
    font-size:.58rem !important;
    white-space:normal !important;
  }}
  .sl-hero {{
    min-height:165px;
    padding:1.2rem;
    border-radius:16px;
  }}
  .sl-hero h1 {{
    font-size:clamp(1.35rem,4.5vw,1.85rem) !important;
  }}
  .sl-hero p {{
    font-size:.9rem !important;
    line-height:1.45;
  }}
  .section-title, .sl-section-title {{
    font-size:1.18rem !important;
  }}
  [data-testid="stMetric"] {{
    min-height:88px;
    padding:.75rem !important;
  }}
  [data-testid="stMetricValue"] {{
    font-size:clamp(1.05rem,3.8vw,1.5rem) !important;
    overflow-wrap:anywhere;
  }}
  .sl-conclusion {{
    padding:.9rem;
    min-height:0;
  }}
  .stApp div[data-testid="stButton"] > button,
  .stApp div[data-testid="stDownloadButton"] > button {{
    min-height:2.8rem;
    height:auto;
    white-space:normal !important;
    overflow-wrap:anywhere;
    padding:.55rem .7rem !important;
    font-size:.9rem !important;
  }}
  [data-testid="stFileUploader"] {{
    width:100%;
  }}
  .sidebar-solar-art svg {{
    width:min(155px,70%);
  }}
}}

@media (max-width: 640px) {{
  [data-testid="stMainBlockContainer"] {{
    padding:.65rem .7rem 1.4rem !important;
  }}
  .stApp [data-testid="stHorizontalBlock"] {{
    gap:.55rem !important;
  }}
  .stApp [data-testid="stHorizontalBlock"] > [data-testid="column"] {{
    flex:1 1 100% !important;
    width:100% !important;
    min-width:100% !important;
    max-width:100% !important;
  }}
  .sl-topbar h2 {{
    font-size:1.18rem !important;
    line-height:1.2 !important;
  }}
  .sl-topbar small {{
    font-size:.55rem !important;
    line-height:1.35 !important;
  }}
  .sl-hero {{
    min-height:155px;
    padding:1rem;
    background-position:60% center;
  }}
  .sl-hero h1 {{
    font-size:1.35rem !important;
  }}
  .sl-hero p {{
    font-size:.84rem !important;
  }}
  .section-kicker {{
    font-size:.66rem !important;
    overflow-wrap:anywhere;
  }}
  .section-title, .sl-section-title {{
    font-size:1.08rem !important;
    line-height:1.3 !important;
  }}
  [data-testid="stMetric"] {{
    min-height:0;
    padding:.8rem !important;
  }}
  [data-testid="stMetricLabel"] {{
    font-size:.78rem !important;
    white-space:normal !important;
  }}
  [data-testid="stMetricValue"] {{
    font-size:1.45rem !important;
  }}
  .sl-conclusion, .sl-manual-tip, .sl-empty-state {{
    padding:.85rem !important;
    font-size:.9rem !important;
  }}
  [data-testid="stExpander"] summary {{
    font-size:.9rem !important;
  }}
  [data-testid="stFileUploader"] section {{
    padding:.65rem !important;
  }}
  .sidebar-solar-art {{
    padding:.6rem 0 .8rem !important;
  }}
  .sidebar-solar-art svg {{
    width:145px;
    max-width:75%;
  }}
  .footer, .sl-footer {{
    font-size:.7rem !important;
    line-height:1.45 !important;
    overflow-wrap:anywhere;
  }}
  .stApp div[data-testid="stButton"] > button,
  .stApp div[data-testid="stDownloadButton"] > button {{
    width:100%;
    font-size:.92rem !important;
  }}
}}

    </style>""", unsafe_allow_html=True)

# Main institutional header: university identity is prominent in the content frame.
logo_uni = ASSETS / "logo_universidad_simon_bolivar.png"
logo_program = ASSETS / ("logo_ingenieria_multimedia_oscuro.png" if dark else "logo_ingenieria_multimedia_claro.png")

main_header, lang_es_col, lang_en_col, light_col, dark_col = st.columns([5.4, 1.2, 1.2, 1.0, 1.0], gap="small")
with main_header:
    uni_col, title_col, program_col = st.columns([2.0, 4.6, 0.7], vertical_alignment="center")
    with uni_col:
        if logo_uni.exists():
            st.image(str(logo_uni), width=190)
    with title_col:
        st.markdown(
            '<div class="sl-topbar"><div><h2>Solar Lab – Integral Insights</h2>'
            '<small>UNIVERSIDAD SIMÓN BOLÍVAR · INGENIERÍA MULTIMEDIA</small></div></div>',
            unsafe_allow_html=True,
        )
    with program_col:
        if logo_program.exists():
            st.image(str(logo_program), width=76)
with lang_es_col:
    st.button("Español", key="lang_es_btn", type="primary" if lang == "es" else "secondary",
              use_container_width=True, on_click=set_language, args=("Español (Colombia)",))
with lang_en_col:
    st.button("English", key="lang_en_btn", type="primary" if lang == "en" else "secondary",
              use_container_width=True, help="English (USA)", on_click=set_language, args=("English (USA)",))
with light_col:
    st.button("☀️ Claro", key="theme_light_btn", type="primary" if not dark else "secondary",
              use_container_width=True, on_click=set_theme, args=(False,))
with dark_col:
    st.button("🌙 Oscuro", key="theme_dark_btn", type="primary" if dark else "secondary",
              use_container_width=True, on_click=set_theme, args=(True,))

with st.sidebar:
    # Ilustración decorativa del panel solar: SVG transparente, adaptable a ambos temas.
    st.markdown(
        """
        <div class="sidebar-solar-art" role="img" aria-label="Panel solar bajo el sol">
          <svg viewBox="0 0 260 178" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <linearGradient id="solarSun" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0" stop-color="#fff7a8"/>
                <stop offset=".55" stop-color="#ffc928"/>
                <stop offset="1" stop-color="#ff9f1c"/>
              </linearGradient>
              <linearGradient id="solarGlass" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0" stop-color="#31c5ff"/>
                <stop offset=".45" stop-color="#0878d8"/>
                <stop offset="1" stop-color="#123b91"/>
              </linearGradient>
              <linearGradient id="solarFrame" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stop-color="#f8fcff"/>
                <stop offset="1" stop-color="#8ea9c3"/>
              </linearGradient>
              <linearGradient id="solarLeaf" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0" stop-color="#b7f36b"/>
                <stop offset="1" stop-color="#35a852"/>
              </linearGradient>
              <filter id="solarGlow" x="-40%" y="-40%" width="180%" height="180%">
                <feGaussianBlur stdDeviation="5"/>
              </filter>
            </defs>
            <g opacity=".22" filter="url(#solarGlow)">
              <circle cx="130" cy="49" r="31" fill="#ffbd28"/>
            </g>
            <g stroke="#f6b72b" stroke-width="4" stroke-linecap="round">
              <path d="M130 5v12M91 17l8 10M169 17l-8 10M72 49h13M175 49h13"/>
            </g>
            <circle cx="130" cy="50" r="29" fill="url(#solarSun)" stroke="#fff0a0" stroke-width="2"/>
            <path d="M89 122l-4 37m89-37 7 37m-92 0h94" fill="none" stroke="url(#solarFrame)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M79 157h102" stroke="#6f879e" stroke-width="5" stroke-linecap="round"/>
            <g transform="translate(25 49) skewX(-13)">
              <rect x="0" y="0" width="184" height="91" rx="7" fill="url(#solarFrame)" stroke="#d8e7f5" stroke-width="2"/>
              <rect x="7" y="7" width="170" height="77" rx="4" fill="url(#solarGlass)" stroke="#eaf7ff" stroke-width="1.5"/>
              <g stroke="#b7eaff" stroke-width="1.4" opacity=".9">
                <path d="M7 32h170M7 58h170M49 7v77M92 7v77M135 7v77"/>
              </g>
              <g fill="#ffffff" opacity=".22">
                <path d="M12 11h31L24 28H8zM55 11h30L67 28H42zM98 11h30l-18 17H85z"/>
              </g>
            </g>
            <g fill="url(#solarLeaf)" stroke="#e0ffad" stroke-width="1.4">
              <path d="M194 139c-1-27 13-43 36-47-1 22-11 39-36 47z"/>
              <path d="M194 140c-17-19-16-35-4-49 13 15 16 31 4 49z"/>
            </g>
            <path d="M194 141l24-39m-24 39-4-40" stroke="#e9ffc8" stroke-width="1.5" fill="none" opacity=".85"/>
            <path d="M31 169c48-7 133-7 193 0" stroke="#28b9ed" stroke-width="2.5" stroke-linecap="round" opacity=".9" fill="none"/>
          </svg>
        </div>
        <style>
          .sidebar-solar-art {
            width: 100%;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 13px 0 17px;
            margin: 0 auto 2px;
          }
          .sidebar-solar-art svg {
            display: block;
            width: min(190px, 76%);
            height: auto;
            overflow: visible;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### " + ("Navegación" if lang == "es" else "Navigation"))
    nav_icons = ["⌂", "▤", "∫", "⚗", "◷", "▧", "ⓘ"]
    for idx, label in enumerate(T["nav"]):
        active = st.session_state.page_index == idx
        st.button(
            f"{nav_icons[idx]}   {label}",
            key=f"nav_page_{idx}",
            type="primary" if active else "secondary",
            use_container_width=True,
            on_click=set_page,
            args=(idx,),
        )

    st.divider()
    st.markdown("### ☀️ " + T["model"])
    st.caption(T["institution"])
    with st.form("solar_analysis_parameters", clear_on_submit=False):
        st.caption(T["analysis_hint"])
        panels = st.number_input(
            T["panels"], min_value=1, max_value=100, value=1, step=1,
            key="analysis_panels",
        )
        pmax = st.slider(
            T["peak"] + " (W)", min_value=50, max_value=600, value=300, step=10,
            key="analysis_peak",
        )
        start = st.slider(
            T["start"], min_value=6.0, max_value=12.0, value=6.0, step=0.5,
            key="analysis_start",
        )
        end = st.slider(
            T["end"], min_value=12.0, max_value=18.0, value=18.0, step=0.5,
            key="analysis_end",
        )
        analyze_clicked = st.form_submit_button(
            T["analyze"], type="primary", use_container_width=True,
        )
    if analyze_clicked:
        st.success(T["analysis_updated"])
    st.divider()
    st.markdown("**" + T["team"] + "**")
    for member in TEAM:
        st.caption("· " + member)

page = T["nav"][st.session_state.page_index]

if end <= start:
    st.error("El intervalo final debe ser mayor que el inicial.")
    st.stop()

def power(t, peak):
    return peak * (1 - ((np.asarray(t, dtype=float) - 12) ** 2) / 36)

def primitive(t, peak):
    return peak * (t - ((t - 12) ** 3) / 108)

def analytic_energy(a, b, peak):
    return float(primitive(b, peak) - primitive(a, peak))

def integrate_trapezoid(a, b, peak, number_of_intervals=2400):
    grid = np.linspace(a, b, number_of_intervals + 1)
    values = power(grid, peak)
    return float(np.trapezoid(values, grid) if hasattr(np, "trapezoid") else np.trapz(values, grid))

def parse_hour(value):
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    text = str(value).strip()
    if ":" in text:
        parts = text.split(":")
        return float(parts[0]) + float(parts[1]) / 60
    return float(text.replace(",", "."))

def section_heading(kicker, title, description):
    st.markdown(
        f'<div class="section-kicker">{kicker}</div><div class="section-title">{title}</div><p class="section-desc">{description}</p>',
        unsafe_allow_html=True,
    )

def make_power_figure(x_values, y_values, title, fill=True, measured_x=None, measured_y=None):
    fig, ax = plt.subplots(figsize=(10, 3.8), dpi=150)
    fig.patch.set_facecolor(C["plot"])
    ax.set_facecolor(C["plot"])
    ax.plot(x_values, y_values, color=C["blue"], linewidth=3, label=T["watts"])
    if fill:
        ax.fill_between(x_values, y_values, color=C["blue"], alpha=.13)
    if measured_x is not None and measured_y is not None:
        ax.scatter(measured_x, measured_y, color=C["green"], s=34, zorder=4, label=T["measurement_title"])
        ax.legend(frameon=False)
    ax.set_title(title, color=C["text"], fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel(T["hour"], color=C["muted"])
    ax.set_ylabel(T["watts"], color=C["muted"])
    ax.tick_params(colors=C["muted"])
    for spine in ax.spines.values():
        spine.set_color(C["line"])
    ax.grid(True, color=C["grid"], alpha=.8, linewidth=.7)
    fig.tight_layout()
    return fig

x = np.linspace(start, end, 2401)
y = power(x, pmax) * panels
peak_total = pmax * panels
energy_wh = analytic_energy(start, end, pmax) * panels
energy_kwh = energy_wh / 1000
numeric_wh = integrate_trapezoid(start, end, pmax) * panels
average_power = energy_wh / (end - start)


def build_dynamic_conclusions(
    language, start_hour, end_hour, peak_per_panel, panel_count,
    calculated_energy_wh, trapezoid_energy_wh, average_watts,
    measured_frame=None, quality_summary=None,
):
    """Generate evidence-based conclusions from the currently selected model and optional CSV."""
    peak_hour = min(max(12.0, float(start_hour)), float(end_hour))

    def format_clock(hour_value):
        total_minutes = int(round(float(hour_value) * 60))
        return f"{(total_minutes // 60) % 24:02d}:{total_minutes % 60:02d}"

    start_label = format_clock(start_hour)
    end_label = format_clock(end_hour)
    peak_label = format_clock(peak_hour)
    total_peak = float(power(peak_hour, peak_per_panel)) * int(panel_count)
    initial_power = float(power(start_hour, peak_per_panel)) * int(panel_count)
    final_power = float(power(end_hour, peak_per_panel)) * int(panel_count)
    absolute_gap = abs(float(calculated_energy_wh) - float(trapezoid_energy_wh))
    relative_gap = (
        absolute_gap / abs(float(calculated_energy_wh)) * 100
        if calculated_energy_wh else 0.0
    )

    includes_morning_rise = float(start_hour) < 12.0
    includes_afternoon_fall = float(end_hour) > 12.0
    if includes_morning_rise and includes_afternoon_fall:
        curve_behaviour_es = (
            f"La potencia aumenta desde {initial_power:,.1f} W a las {start_label} "
            f"hasta su máximo al mediodía, y después desciende hasta {final_power:,.1f} W "
            f"a las {end_label}."
        )
        curve_behaviour_en = (
            f"Power rises from {initial_power:,.1f} W at {start_label} "
            f"to its noon peak, then decreases to {final_power:,.1f} W "
            f"at {end_label}."
        )
    elif includes_morning_rise:
        curve_behaviour_es = (
            f"En el intervalo seleccionado, la potencia aumenta desde {initial_power:,.1f} W a las {start_label} "
            f"hasta el máximo de {total_peak:,.1f} W al mediodía."
        )
        curve_behaviour_en = (
            f"Within the selected interval, power rises from {initial_power:,.1f} W at {start_label} "
            f"to its {total_peak:,.1f} W peak at noon."
        )
    elif includes_afternoon_fall:
        curve_behaviour_es = (
            f"El intervalo comienza en el máximo de {total_peak:,.1f} W al mediodía "
            f"y desciende hasta {final_power:,.1f} W a las {end_label}."
        )
        curve_behaviour_en = (
            f"The interval begins at the {total_peak:,.1f} W noon peak "
            f"and declines to {final_power:,.1f} W at {end_label}."
        )
    else:
        curve_behaviour_es = (
            f"La potencia modelada se mantiene en {total_peak:,.1f} W en el intervalo seleccionado."
        )
        curve_behaviour_en = (
            f"Modelled power remains at {total_peak:,.1f} W over the selected interval."
        )

    if language == "es":
        conclusions = [
            (
                "Comportamiento de la potencia",
                f"Con {int(panel_count)} panel(es) de {float(peak_per_panel):,.1f} W cada uno, "
                f"el modelo alcanza {total_peak:,.1f} W a las {peak_label}. "
                + curve_behaviour_es
            ),
            (
                "Energía generada",
                f"La integral definida estima {float(calculated_energy_wh):,.3f} Wh "
                f"({float(calculated_energy_wh) / 1000:,.4f} kWh) en {float(end_hour)-float(start_hour):.2f} horas. "
                f"La potencia promedio es {float(average_watts):,.2f} W. "
                f"La regla del trapecio difiere {absolute_gap:.6f} Wh "
                f"({relative_gap:.6f} %) del resultado analítico."
            ),
        ]
    else:
        conclusions = [
            (
                "Power behaviour",
                f"With {int(panel_count)} panel(s) rated at {float(peak_per_panel):,.1f} W each, "
                f"the model reaches {total_peak:,.1f} W at {peak_label}. "
                + curve_behaviour_en
            ),
            (
                "Energy generated",
                f"Definite integration estimates {float(calculated_energy_wh):,.3f} Wh "
                f"({float(calculated_energy_wh) / 1000:,.4f} kWh) over {float(end_hour)-float(start_hour):.2f} hours. "
                f"Average power is {float(average_watts):,.2f} W. "
                f"The trapezoidal rule differs from the analytical result by {absolute_gap:.6f} Wh "
                f"({relative_gap:.6f} %)."
            ),
        ]

    if measured_frame is not None and quality_summary is not None and len(measured_frame) >= 2:
        measured_data = measured_frame.copy()
        measured_x = pd.to_numeric(measured_data["hora"], errors="coerce").to_numpy(dtype=float)
        measured_y = pd.to_numeric(measured_data["potencia_w"], errors="coerce").to_numpy(dtype=float)
        usable = np.isfinite(measured_x) & np.isfinite(measured_y)
        measured_x = measured_x[usable]
        measured_y = measured_y[usable]
        measured_count = int(len(measured_x))
        measured_energy = float(quality_summary["energy"])
        measured_r2_text_es = ""
        measured_r2_text_en = ""
        if measured_count >= 3 and len(np.unique(measured_x)) >= 3:
            coefficients = np.polyfit(measured_x, measured_y, 2)
            predicted = np.polyval(coefficients, measured_x)
            residual_sum = float(np.sum((measured_y - predicted) ** 2))
            total_sum = float(np.sum((measured_y - measured_y.mean()) ** 2))
            measured_r2 = 1 - residual_sum / total_sum if total_sum else 1.0
            measured_r2_text_es = f" El ajuste cuadrático presenta R² = {measured_r2:.4f}."
            measured_r2_text_en = f" The quadratic fit has R² = {measured_r2:.4f}."

        if language == "es":
            reliability = (
                f"Se analizaron {measured_count} registros válidos. El indicador orientativo de calidad "
                f"es {float(quality_summary['score']):.0f}/100; se detectaron "
                f"{int(quality_summary['incomplete'])} filas incompletas, "
                f"{int(quality_summary['duplicates'])} horas duplicadas, "
                f"{int(quality_summary['negative'])} potencias negativas y "
                f"{int(quality_summary['outliers'])} posibles valores atípicos."
                + measured_r2_text_es
                + f" La energía integrada desde el CSV es {measured_energy:,.3f} Wh. "
                "Los datos medidos se presentan como evidencia experimental y no deben confundirse "
                "con la estimación del modelo hipotético."
            )
        else:
            reliability = (
                f"{measured_count} valid records were analysed. The indicative data-quality score is "
                f"{float(quality_summary['score']):.0f}/100; the review found "
                f"{int(quality_summary['incomplete'])} incomplete rows, "
                f"{int(quality_summary['duplicates'])} duplicate times, "
                f"{int(quality_summary['negative'])} negative power values and "
                f"{int(quality_summary['outliers'])} potential outliers."
                + measured_r2_text_en
                + f" Energy integrated from the CSV is {measured_energy:,.3f} Wh. "
                "Measured data are experimental evidence and should not be confused with "
                "the hypothetical model estimate."
            )
        conclusions.append((
            "Confiabilidad y limitaciones" if language == "es" else "Reliability and limitations",
            reliability,
        ))
        source_label = (
            "Análisis del modelo configurado acompañado de indicadores de las mediciones reales cargadas."
            if language == "es" else
            "Configured model analysis accompanied by indicators from the uploaded real measurements."
        )
    else:
        if language == "es":
            reliability = (
                "Este análisis utiliza un modelo cuadrático hipotético, no mediciones instrumentales. "
                "No hay todavía una puntuación de calidad de datos reales ni un ajuste experimental. "
                "El modelo no incorpora por sí mismo sombras, nubosidad, temperatura, orientación ni pérdidas "
                "de conversión; por ello, sus resultados son estimaciones académicas."
            )
            source_label = "Conclusiones calculadas dinámicamente a partir del modelo hipotético y de los parámetros seleccionados."
        else:
            reliability = (
                "This analysis uses a hypothetical quadratic model, not instrument measurements. "
                "No real-data quality score or experimental fit is available yet. "
                "The model does not itself account for shading, cloud cover, temperature, orientation "
                "or conversion losses; its results are therefore academic estimates."
            )
            source_label = "Conclusions dynamically calculated from the hypothetical model and selected parameters."
        conclusions.append((
            "Confiabilidad y limitaciones" if language == "es" else "Reliability and limitations",
            reliability,
        ))

    return source_label, conclusions


# ------------------------------ OVERVIEW ------------------------------
if page == T["nav"][0]:
    st.markdown(
        f'<div class="sl-hero"><div class="sl-hero-content"><div class="sl-eyebrow">{T["course"]}</div>'
        f'<h1>Solar Lab – Integral Insights</h1><p>{T["intro"]}</p></div></div>',
        unsafe_allow_html=True,
    )
    quality_now = st.session_state.measurement_quality
    quality_value = f'{quality_now["score"]:.0f}%' if quality_now else "—"
    metric_cols = st.columns(4, gap="medium")
    with metric_cols[0]:
        st.metric(T["power"], f"{peak_total:,.0f} W")
    with metric_cols[1]:
        st.metric(T["energy"], f"{energy_wh:,.1f} Wh")
    with metric_cols[2]:
        st.metric(T["average"], f"{average_power:,.1f} W")
    with metric_cols[3]:
        st.metric("Calidad de datos" if lang == "es" else "Data quality", quality_value,
                  help="Se calcula después de cargar mediciones reales" if lang == "es" else "Calculated after uploading real measurements")
    st.write("")
    left_chart, right_chart = st.columns([1.25, 1], gap="medium")
    with left_chart:
        st.markdown(f'<div class="sl-panel"><h3>📈 {T["curve_title"]}</h3><p class="sl-section-sub">{T["curve_desc"]}</p></div>', unsafe_allow_html=True)
        fig = make_power_figure(x, y, T["curve_title"])
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
    with right_chart:
        st.markdown(
            f'<div class="sl-panel"><h3>📊 {("Energía acumulada" if lang == "es" else "Accumulated energy")}</h3>'
            f'<p class="sl-section-sub">{("Integral de potencia desde la hora inicial" if lang == "es" else "Integrated power since the start time")}</p></div>',
            unsafe_allow_html=True,
        )
        energy_curve = np.array([analytic_energy(start, float(t), pmax) * panels for t in x])
        efig, eax = plt.subplots(figsize=(8, 3.8), dpi=150)
        efig.patch.set_facecolor(C["plot"])
        eax.set_facecolor(C["plot"])
        eax.plot(x, energy_curve, color=C["green"], linewidth=3)
        eax.fill_between(x, energy_curve, color=C["green"], alpha=.15)
        eax.set_xlabel(T["hour"], color=C["muted"])
        eax.set_ylabel("Wh", color=C["muted"])
        eax.tick_params(colors=C["muted"])
        for spine in eax.spines.values():
            spine.set_color(C["line"])
        eax.grid(True, color=C["grid"], alpha=.8)
        efig.tight_layout()
        st.pyplot(efig, use_container_width=True)
        plt.close(efig)

    st.markdown(
        f'<div class="sl-section-title">🏅 {("Conclusiones analíticas" if lang == "es" else "Analytical conclusions")}</div>',
        unsafe_allow_html=True,
    )
    dashboard_source, conclusions = build_dynamic_conclusions(
        lang, start, end, pmax, panels,
        energy_wh, numeric_wh, average_power,
        st.session_state.measurements,
        st.session_state.measurement_quality,
    )
    conclusion_cols = st.columns(3, gap="medium")
    for col, (title, description), number in zip(conclusion_cols, conclusions, ["1", "2", "3"]):
        with col:
            st.markdown(
                f'<div class="sl-conclusion"><strong><span class="sl-index">{number}</span> {title}</strong>'
                f'<p>{description}</p></div>',
                unsafe_allow_html=True,
            )

    st.write("")
    action_a, action_b, action_c = st.columns([1.35, 1, 1], gap="medium")
    model_csv = pd.DataFrame({"hora": x, "potencia_w": y, "energia_acumulada_wh": energy_curve})
    csv_data = model_csv.to_csv(index=False).encode("utf-8-sig")
    chart_png = io.BytesIO()
    export_fig = make_power_figure(x, y, T["curve_title"])
    export_fig.savefig(chart_png, format="png", dpi=180, bbox_inches="tight")
    plt.close(export_fig)
    with action_a:
        st.button(
            "📑  " + ("Generar informe PDF + CSV" if lang == "es" else "Open PDF + CSV reports"),
            key="dashboard_report_btn", type="primary", use_container_width=True,
            on_click=set_page, args=(5,),
        )
    with action_b:
        st.download_button(
            "📥  " + ("Descargar datos CSV" if lang == "es" else "Download CSV data"),
            csv_data, "solar_lab_datos.csv", "text/csv", use_container_width=True,
        )
    with action_c:
        st.download_button(
            "🖼️  " + ("Descargar gráfica" if lang == "es" else "Download chart"),
            chart_png.getvalue(), "solar_lab_curva.png", "image/png", use_container_width=True,
        )
    # El pie institucional global se muestra una sola vez al final de la aplicación.

# ------------------------------ MEASUREMENTS ------------------------------
elif page == T["nav"][1]:
    section_heading("03  /  EXPERIMENTAL DATA", T["measurement_title"], T["measurement_desc"])
    template = pd.DataFrame({
        "hora": ["06:00", "08:00", "10:00", "12:00", "14:00", "16:00", "18:00"],
        "potencia_w": [0, 133.33, 233.33, 300, 233.33, 133.33, 0],
    })
    st.download_button(
        T["template"],
        template.to_csv(index=False).encode("utf-8-sig"),
        "plantilla_mediciones_solar.csv",
        "text/csv",
    )
    uploaded = st.file_uploader(T["upload"], type=["csv"])
    if uploaded is not None:
        try:
            source = pd.read_csv(uploaded)
            if not {"hora", "potencia_w"}.issubset(source.columns):
                st.error(T["invalid_csv"])
            else:
                data = source[["hora", "potencia_w"]].copy()
                data["hora"] = data["hora"].apply(
                    lambda value: np.nan if pd.isna(value) else parse_hour(value)
                )
                data["potencia_w"] = pd.to_numeric(data["potencia_w"], errors="coerce")
                incomplete_count = int(data.isna().any(axis=1).sum())
                data = data.dropna().sort_values("hora")
                negative_count = int((data["potencia_w"] < 0).sum())
                duplicate_count = int(data.duplicated(subset=["hora"]).sum())
                outlier_count = 0
                if len(data) >= 4:
                    q1, q3 = data["potencia_w"].quantile([.25, .75])
                    iqr = q3 - q1
                    outlier_count = int(((data["potencia_w"] < q1 - 1.5 * iqr) | (data["potencia_w"] > q3 + 1.5 * iqr)).sum())
                if negative_count:
                    st.warning(T["negative_warning"])
                data = data[data["potencia_w"] >= 0].groupby("hora", as_index=False)["potencia_w"].mean()
                if len(data) < 2 or data["hora"].nunique() < 2:
                    st.error(T["need_rows"])
                    st.session_state.measurements = None
                    st.session_state.measurement_quality = None
                else:
                    integrated = float(np.trapezoid(data["potencia_w"], data["hora"]) if hasattr(np, "trapezoid") else np.trapz(data["potencia_w"], data["hora"]))
                    score = max(0, 100 - min(30, incomplete_count * 5) - min(25, duplicate_count * 5) - min(25, negative_count * 10) - min(20, outlier_count * 3))
                    data["energia_acumulada_wh"] = np.r_[0, np.cumsum(np.diff(data["hora"]) * (data["potencia_w"].to_numpy()[1:] + data["potencia_w"].to_numpy()[:-1]) / 2)]
                    st.session_state.measurements = data
                    st.session_state.measurement_quality = {
                        "incomplete": incomplete_count, "duplicates": duplicate_count,
                        "negative": negative_count, "outliers": outlier_count,
                        "score": score, "energy": integrated,
                    }
        except (ValueError, TypeError, ZeroDivisionError):
            st.error(T["invalid_time"])
        except Exception as exc:
            st.error(f"{T['invalid_csv']} ({exc})")

    measured = st.session_state.measurements
    quality = st.session_state.measurement_quality
    if measured is not None and quality is not None:
        section_heading("04  /  DATA QUALITY", T["quality"], T["quality_note"])
        q1, q2, q3, q4, q5 = st.columns(5)
        q1.metric(T["valid"], len(measured))
        q2.metric(T["incomplete"], quality["incomplete"])
        q3.metric(T["duplicates"], quality["duplicates"])
        q4.metric(T["negative"], quality["negative"])
        q5.metric(T["score"], f'{quality["score"]:.0f}/100')
        st.metric(T["measured_energy"], f'{quality["energy"]:,.3f} Wh')
        st.dataframe(measured, use_container_width=True, hide_index=True)
        fig = make_power_figure(measured["hora"], measured["potencia_w"], T["measurement_curve"], fill=False)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        if len(measured) >= 3:
            mx = measured["hora"].to_numpy(dtype=float)
            my = measured["potencia_w"].to_numpy(dtype=float)
            coeff = np.polyfit(mx, my, 2)
            fit_x = np.linspace(mx.min(), mx.max(), 240)
            fit_y = np.polyval(coeff, fit_x)
            residual = my - np.polyval(coeff, mx)
            ss_res = float(np.sum(residual ** 2))
            ss_tot = float(np.sum((my - my.mean()) ** 2))
            r_squared = 1 - ss_res / ss_tot if ss_tot else 1.0
            fit_fig, fit_ax = plt.subplots(figsize=(10, 3.8), dpi=150)
            fit_fig.patch.set_facecolor(C["plot"])
            fit_ax.set_facecolor(C["plot"])
            fit_ax.scatter(mx, my, color=C["green"], s=42, label=T["measurement_title"])
            fit_ax.plot(fit_x, fit_y, color=C["blue"], linewidth=2.8, label=T["curve_fit"])
            fit_ax.set_title(T["measurement_curve"], color=C["text"], fontsize=13, fontweight="bold")
            fit_ax.set_xlabel(T["hour"], color=C["muted"])
            fit_ax.set_ylabel(T["watts"], color=C["muted"])
            fit_ax.tick_params(colors=C["muted"])
            fit_ax.grid(True, color=C["grid"], alpha=.8)
            fit_ax.legend(frameon=False)
            fit_fig.tight_layout()
            st.pyplot(fit_fig, use_container_width=True)
            plt.close(fit_fig)
            st.metric(T["r2"], f"{r_squared:.4f}")
        else:
            st.info("Se requieren al menos tres horas distintas para calcular un ajuste cuadrático." if lang == "es" else "At least three distinct times are required for a quadratic fit.")
    else:
        st.markdown(
            f'<div class="sl-empty-state"><span class="sl-empty-icon">ⓘ</span><span>{T["no_measurements"]}</span></div>',
            unsafe_allow_html=True,
        )

# ------------------------------ INTEGRAL CALCULUS ------------------------------
elif page == T["nav"][2]:
    section_heading("05  /  MATHEMATICAL MODEL", T["integral_title"], T["integral_desc"])
    st.latex(r"P(t)=P_{\max}\left(1-\frac{(t-12)^2}{36}\right)")
    st.latex(r"E=\int_a^b P(t)\,dt")
    result_cols = st.columns(3)
    result_cols[0].metric(T["analytic"], f"{energy_wh:,.4f} Wh")
    result_cols[1].metric(T["numeric"], f"{numeric_wh:,.4f} Wh")
    result_cols[2].metric(T["difference"], f"{abs(energy_wh-numeric_wh):.6f} Wh")
    with st.expander("Desarrollo matemático / Mathematical derivation", expanded=True):
        st.markdown("**" + T["function"] + "**")
        st.latex(r"P(t)=P_{\max}-\frac{P_{\max}}{36}(t-12)^2")
        st.markdown("**" + T["antiderivative"] + "**")
        st.latex(r"F(t)=P_{\max}\left(t-\frac{(t-12)^3}{108}\right)")
        st.markdown("**" + T["analytic"] + "**")
        st.latex(r"E=F(b)-F(a)")
        st.caption(f'{T["steps"]}: 2400')
    st.divider()
    section_heading("06  /  GEOMETRY", T["geometry"], T["area_note"])
    g1, g2 = st.columns(2)
    with g1:
        panel_length = st.number_input(T["length_panel"], min_value=.1, max_value=5.0, value=1.7, step=.05)
    with g2:
        panel_width = st.number_input(T["width_panel"], min_value=.1, max_value=5.0, value=1.0, step=.05)
    st.metric(T["panel_area"], f"{panel_length * panel_width * panels:.3f} m²")
    st.latex(r"A_{\mathrm{total}}=N\cdot L\cdot W")
    st.divider()
    st.markdown("**Volumen de revolución / Volume of revolution**")
    v1, v2, v3 = st.columns(3)
    with v1:
        r0 = st.number_input(T["radius"], min_value=.001, max_value=1.0, value=.1, step=.01)
    with v2:
        slope = st.number_input(T["slope"], min_value=0.0, max_value=1.0, value=.05, step=.01)
    with v3:
        length = st.number_input(T["length"], min_value=.1, max_value=10.0, value=2.0, step=.1)
    volume = math.pi * (r0**2 * length + r0 * slope * length**2 + slope**2 * length**3 / 3)
    st.metric(T["volume"], f"{volume:.6f} m³")
    st.latex(r"V=\pi\int_0^L(r_0+mx)^2\,dx")

# ------------------------------ HYPOTHESES ------------------------------
elif page == T["nav"][3]:
    section_heading("07  /  SCENARIO LAB", T["hyp_title"], T["hyp_desc"])
    variation = st.slider(T["variation"], min_value=-50, max_value=50, value=0, step=5)
    hyp_peak = pmax * (1 + variation / 100)
    hyp_energy = analytic_energy(start, end, hyp_peak) * panels
    baseline_energy = energy_wh
    hc1, hc2, hc3 = st.columns(3)
    hc1.metric(T["base"], f"{baseline_energy/1000:,.4f} kWh")
    hc2.metric(T["hypothesis"], f"{hyp_energy/1000:,.4f} kWh")
    hc3.metric("Cambio" if lang == "es" else "Change", f"{variation:+d}%")
    hx = np.linspace(start, end, 1000)
    hfig, hax = plt.subplots(figsize=(10, 3.8), dpi=150)
    hfig.patch.set_facecolor(C["plot"])
    hax.set_facecolor(C["plot"])
    hax.plot(hx, power(hx, pmax)*panels, color=C["muted"], linewidth=2.4, label=T["base"])
    hax.plot(hx, power(hx, hyp_peak)*panels, color=C["blue"], linewidth=3, label=T["hypothesis"])
    hax.fill_between(hx, power(hx, hyp_peak)*panels, color=C["blue"], alpha=.12)
    hax.set_xlabel(T["hour"], color=C["muted"]); hax.set_ylabel(T["watts"], color=C["muted"])
    hax.set_title(T["hyp_title"], color=C["text"], fontweight="bold")
    hax.tick_params(colors=C["muted"]); hax.grid(True, color=C["grid"], alpha=.8); hax.legend(frameon=False)
    hfig.tight_layout()
    st.pyplot(hfig, use_container_width=True)
    plt.close(hfig)
    if st.button(T["save"], type="primary"):
        st.session_state.history.append({
            T["date"]: datetime.now().strftime("%Y-%m-%d %H:%M"),
            T["variation_col"]: variation,
            T["count_col"]: int(panels),
            T["energy_col"]: hyp_energy / 1000,
            T["interval"]: f"{start:g}:00–{end:g}:00",
        })
        st.success(T["saved"])

# ------------------------------ HISTORY ------------------------------
elif page == T["nav"][4]:
    section_heading("08  /  SESSION RECORD", T["history_title"], T["history_desc"])
    if st.session_state.history:
        history_frame = pd.DataFrame(st.session_state.history)
        st.dataframe(history_frame, use_container_width=True, hide_index=True)
        st.download_button(T["csv"], history_frame.to_csv(index=False).encode("utf-8-sig"), "historial_solar_lab.csv", "text/csv")
        if st.button(T["clear"]):
            st.session_state.history = []
            st.rerun()
    else:
        st.markdown(
            f'<div class="sl-empty-state"><span class="sl-empty-icon">◷</span><span>{T["empty_history"]}</span></div>',
            unsafe_allow_html=True,
        )

# ------------------------------ REPORTS ------------------------------
elif page == T["nav"][5]:
    section_heading("09  /  EXPORT CENTER", T["report_title"], T["report_desc"])
    report_rows = [
        ["Indicador" if lang == "es" else "Metric", "Resultado" if lang == "es" else "Result"],
        [T["panels"], str(panels)],
        [T["power"], f"{peak_total:.2f} W"],
        [T["period"], f"{start:g}:00 – {end:g}:00"],
        [T["analytic"], f"{energy_wh:.4f} Wh"],
        [T["numeric"], f"{numeric_wh:.4f} Wh"],
        [T["difference"], f"{abs(energy_wh-numeric_wh):.6f} Wh"],
    ]

    report_measurements = st.session_state.measurements
    report_quality = st.session_state.measurement_quality
    report_source_label, report_conclusions = build_dynamic_conclusions(
        lang, start, end, pmax, panels,
        energy_wh, numeric_wh, average_power,
        report_measurements, report_quality,
    )
    if report_measurements is not None and report_quality is not None:
        report_rows.extend([
            ["Registros medidos" if lang == "es" else "Measured records", str(len(report_measurements))],
            ["Energía medida" if lang == "es" else "Measured energy", f"{float(report_quality['energy']):,.3f} Wh"],
            ["Calidad de datos" if lang == "es" else "Data quality", f"{float(report_quality['score']):.0f}/100"],
        ])
    report_buffer = io.BytesIO()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="SolarTitle", parent=styles["Title"], textColor=colors.HexColor("#1769AA"), fontSize=20, leading=24))
    story = []
    if logo_uni.exists():
        story.append(RLImage(str(logo_uni), width=5.0*cm, height=1.35*cm, kind="proportional"))
    story += [
        Paragraph("Solar Lab – Integral Insights", styles["SolarTitle"]),
        Paragraph(T["subtitle"], styles["Heading2"]),
        Spacer(1, 8),
        Paragraph(T["institution"], styles["BodyText"]),
        Spacer(1, 8),
        Paragraph("<b>" + T["team"] + ":</b> " + " · ".join(TEAM), styles["BodyText"]),
        Paragraph("<b>Docentes:</b> " + " · ".join(TEACHERS), styles["BodyText"]),
        Spacer(1, 14),
    ]
    report_table = Table(report_rows, colWidths=[7.2*cm, 8.2*cm])
    report_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1769AA")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), .45, colors.HexColor("#D4DFEC")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F2F6FB")]),
        ("PADDING", (0,0), (-1,-1), 8),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story += [
        report_table, Spacer(1, 14),
        Paragraph("Conclusiones analíticas" if lang == "es" else "Analytical conclusions", styles["Heading2"]),
        Paragraph(report_source_label, styles["BodyText"]),
        Spacer(1, 7),
    ]
    for conclusion_title, conclusion_text in report_conclusions:
        story.append(Paragraph("<b>" + conclusion_title + "</b>", styles["Heading3"]))
        story.append(Paragraph(conclusion_text, styles["BodyText"]))
        story.append(Spacer(1, 7))
    story += [
        Spacer(1, 4),
        Paragraph(T["caution"], styles["BodyText"]),
    ]
    SimpleDocTemplate(report_buffer, pagesize=A4, rightMargin=1.7*cm, leftMargin=1.7*cm, topMargin=1.5*cm, bottomMargin=1.5*cm).build(story)
    pdf_bytes = report_buffer.getvalue()

    grid = np.linspace(start, end, 241)
    export = pd.DataFrame({
        "hora": grid,
        "potencia_w": power(grid, pmax) * panels,
        "energia_acumulada_wh": [analytic_energy(start, t, pmax) * panels for t in grid],
    })
    csv_bytes = export.to_csv(index=False).encode("utf-8-sig")
    package = io.BytesIO()
    conclusions_text = "\n\n".join(
        title + "\n" + text for title, text in report_conclusions
    )
    with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("informe_solar_lab.pdf", pdf_bytes)
        archive.writestr("datos_solar_lab.csv", csv_bytes)
        archive.writestr("conclusiones_analiticas.txt", report_source_label + "\n\n" + conclusions_text)
        archive.writestr("README.txt", T["institution"] + "\n" + "Solar Lab – Integral Insights")
    dl1, dl2, dl3 = st.columns(3)
    with dl1:
        st.download_button(T["pdf"], pdf_bytes, "informe_solar_lab_integral_insights.pdf", "application/pdf", type="primary", use_container_width=True)
    with dl2:
        st.download_button(T["csv"], csv_bytes, "datos_solar_lab.csv", "text/csv", use_container_width=True)
    with dl3:
        st.download_button(T["zip"], package.getvalue(), "solar_lab_paquete_completo.zip", "application/zip", use_container_width=True)
    st.markdown(f'<div class="note-card">{T["caution"]}</div>', unsafe_allow_html=True)

elif page == T["nav"][6]:
    if lang == "es":
        section_heading(
            "10  /  GUÍA DE USO",
            "Manual de usuario",
            "Conoce el propósito del laboratorio y sigue esta guía para configurar, analizar e interpretar una simulación.",
        )
        st.markdown(
            """
            ### ¿Para qué se construyó Solar Lab?
            Solar Lab – Integral Insights es un laboratorio académico para la asignatura **Cálculo Integral**
            de Ingeniería Multimedia de la Universidad Simón Bolívar. Su propósito es mostrar cómo una función
            de potencia solar puede analizarse mediante una integral definida para estimar la energía acumulada.
            También permite contrastar el modelo matemático con mediciones experimentales cargadas por el usuario.

            El modelo de referencia es idealizado: representa una curva cuadrática de potencia a lo largo del día.
            No es un pronóstico meteorológico ni una medición certificada de una instalación fotovoltaica.
            """
        )
        st.markdown("### 1. Configura y ejecuta el análisis")
        st.markdown(
            """
            Los controles están en el panel lateral, bajo **Parámetros del modelo**:

            - **Número de paneles:** cantidad de paneles considerados en la simulación.
            - **Potencia máxima por panel (W):** potencia máxima individual usada por el modelo.
            - **Hora inicial y hora final:** intervalo que se analizará.

            Ajusta los valores y pulsa **🔎 Analizar parámetros**. Ese botón aplica los cuatro valores
            y actualiza juntos los indicadores, las dos gráficas y las conclusiones. Mientras no pulses
            Analizar, se conserva el último análisis aplicado.
            """
        )
        st.markdown("### 2. ¿Qué encontrarás en cada sección?")
        with st.container(border=True):
            st.markdown(
                """
                **⌂ Resumen**

                Presenta los indicadores principales, la curva de potencia, la energía acumulada y las
                tres conclusiones analíticas. Desde aquí puedes descargar los datos CSV y la gráfica, o
                ir a Informes para generar el documento completo.
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **▤ Mediciones**

                Descarga la plantilla CSV o carga tus propios datos. El archivo debe incluir las columnas
                **hora** y **potencia_w**. La hora se acepta como **08:30** o como valor decimal **8.5**.
                La sección revisa registros incompletos, horas duplicadas, potencias negativas y posibles
                valores atípicos; calcula energía integrada y, con al menos tres horas distintas, presenta
                un ajuste cuadrático y su coeficiente R².
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **∫ Cálculo integral**

                Muestra la función de potencia, su antiderivada y la comparación entre la integración
                analítica y la regla del trapecio. Incluye ejercicios geométricos para calcular el área
                total de los paneles y el volumen de un sólido de revolución.
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **⚗ Hipótesis**

                Permite variar la potencia máxima para comparar el escenario base con una hipótesis
                de cambio entre −50 % y +50 %. Pulsa **Guardar escenario** para registrar la hipótesis
                en el Historial.
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **◷ Historial**

                Muestra los escenarios guardados desde Hipótesis, permite descargar el registro en CSV
                y limpiar los registros de la sesión. **Importante:** actualmente el historial es temporal;
                se conserva durante la sesión activa y no es una base de datos permanente.
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **▧ Informes**

                Genera el informe PDF con los parámetros, resultados de integración y conclusiones
                analíticas. También permite descargar los datos CSV y un paquete ZIP que contiene el PDF,
                el CSV y un archivo de texto con las conclusiones.
                """
            )
        st.markdown("### 3. Cómo interpretar las conclusiones")
        st.markdown(
            """
            - **Comportamiento de la potencia:** explica el máximo del modelo y si la potencia aumenta,
              disminuye o ambas cosas dentro del intervalo elegido.
            - **Energía generada:** informa la energía obtenida con la integral definida, la potencia
              promedio y la diferencia entre los métodos analítico y numérico.
            - **Confiabilidad y limitaciones:** aclara si el análisis proviene del modelo hipotético o
              de un CSV; cuando hay mediciones, resume sus indicadores de calidad y el ajuste R² cuando
              existen suficientes datos.

            Las conclusiones se actualizan al pulsar **Analizar parámetros**. Cuando se cargan mediciones
            CSV, sus resultados experimentales se incorporan al análisis y se distinguen de la estimación
            del modelo.
            """
        )
        st.markdown(
            '<div class="sl-manual-tip"><span class="sl-tip-icon">💡</span>'
            '<span><strong>Recomendación:</strong> comienza con los valores predeterminados, pulsa Analizar, '
            'modifica un parámetro a la vez y compara cómo cambian las curvas, la energía y las conclusiones.</span></div>',
            unsafe_allow_html=True,
        )
    else:
        section_heading(
            "10  /  USER GUIDE",
            "User guide",
            "Learn the purpose of the laboratory and follow this guide to configure, analyse and interpret a simulation.",
        )
        st.markdown(
            """
            ### What is Solar Lab for?
            Solar Lab – Integral Insights is an academic laboratory for the **Integral Calculus** course
            in the Multimedia Engineering programme at Universidad Simón Bolívar. It demonstrates how
            a solar power function can be analysed with a definite integral to estimate accumulated energy.
            It also allows users to compare the mathematical model with uploaded experimental measurements.

            The reference model is an idealised quadratic power curve throughout the day. It is not a
            weather forecast or a certified measurement of a photovoltaic installation.
            """
        )
        st.markdown("### 1. Configure and run an analysis")
        st.markdown(
            """
            The controls are in the sidebar under **Model parameters**:

            - **Number of panels:** number of panels included in the simulation.
            - **Maximum power per panel (W):** the individual peak power used by the model.
            - **Start time and end time:** the interval to analyse.

            Set the values and press **🔎 Analyze parameters**. This applies all four values and updates
            the indicators, both charts and the conclusions together. Until you press Analyze, the
            last applied analysis remains displayed.
            """
        )
        st.markdown("### 2. What each section does")
        with st.container(border=True):
            st.markdown(
                """
                **⌂ Overview**

                Shows the key indicators, power curve, accumulated energy and three analytical conclusions.
                You can download the CSV data and chart, or open Reports to generate the full document.
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **▤ Measurements**

                Download the CSV template or upload your own data. The file must contain **hora** and
                **potencia_w** columns. Time accepts **08:30** or decimal values such as **8.5**.
                The section checks incomplete records, duplicate times, negative power and potential
                outliers; it integrates energy and, with at least three distinct times, displays a
                quadratic fit and its R-squared value.
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **∫ Integral calculus**

                Shows the power function, its antiderivative and a comparison between analytical
                integration and the trapezoidal rule. It also includes geometry exercises for total
                panel area and the volume of a solid of revolution.
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **⚗ Hypotheses**

                Change maximum power to compare the baseline with a hypothesis ranging from −50 % to
                +50 %. Press **Save scenario** to add the hypothesis to History.
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **◷ History**

                Displays scenarios saved from Hypotheses, lets you download the records as CSV and clear
                the current session's records. **Important:** history is temporary; it remains available
                during the active session and is not stored in a permanent database.
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **▧ Reports**

                Generates a PDF report with the parameters, integration results and analytical conclusions.
                You can also download the CSV data and a ZIP package containing the PDF, CSV and a text
                file with the conclusions.
                """
            )
        st.markdown("### 3. Understanding the conclusions")
        st.markdown(
            """
            - **Power behaviour:** explains the model's peak and whether power increases, decreases or
              does both within the selected interval.
            - **Energy generated:** reports definite-integral energy, average power and the difference
              between analytical and numerical methods.
            - **Reliability and limitations:** identifies whether the analysis comes from the hypothetical
              model or a CSV; when measurements are available, it summarises data-quality indicators and
              the R-squared fit when enough data points exist.

            Conclusions update when you press **Analyze parameters**. When CSV measurements are uploaded,
            their experimental results are included and distinguished from the model estimate.
            """
        )
        st.markdown(
            '<div class="sl-manual-tip"><span class="sl-tip-icon">💡</span>'
            '<span><strong>Tip:</strong> start with the default values, press Analyze, change one parameter '
            'at a time and compare how the curves, energy and conclusions respond.</span></div>',
            unsafe_allow_html=True,
        )


st.divider()
st.markdown(
    f'<div class="footer">Solar Lab – Integral Insights · {T["institution"]}<br><strong>Docentes:</strong> {" · ".join(TEACHERS)}<br>© Proyecto académico · Ingeniería Multimedia</div>',
    unsafe_allow_html=True,
)
