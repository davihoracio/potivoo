"""App Streamlit: previsão de atraso de voos partindo de Natal (SBSG).

Páginas previstas: "Vai atrasar?", "Panorama" e "Sobre o modelo".
"""
from pathlib import Path

import joblib
import streamlit as st

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "modelo.joblib"

st.set_page_config(page_title="Voos Natal: vai atrasar?", page_icon="✈️")


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


pagina = st.sidebar.radio("Página", ["Vai atrasar?", "Panorama", "Sobre o modelo"])

if pagina == "Vai atrasar?":
    st.title("Vai atrasar?")
    if not MODEL_PATH.exists():
        st.info("Modelo ainda não treinado. Rode notebooks/03_modelagem.ipynb.")
    # TODO (P3): formulário com companhia, destino, data e hora prevista
elif pagina == "Panorama":
    st.title("Panorama")
    # TODO (P3): gráficos da exploração salvos em figures/
else:
    st.title("Sobre o modelo")
    # TODO (P3): métricas vs baseline e limitações
