
"""App Streamlit: previsão de atraso de voos partindo de Natal (SBSG)."""

import json
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))
from src.features import criar_features

ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = ROOT / "models" / "modelo.joblib"
METRICAS_PATH = ROOT / "models" / "metricas.json"


st.set_page_config(
    page_title="Voos Natal: vai atrasar?",
    page_icon="✈️"
)


@st.cache_data
def load_metricas():
    with open(METRICAS_PATH, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


# carregando modelo
@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


pagina = st.sidebar.radio(
    "Página",
    ["Vai atrasar?", "Panorama", "Sobre o modelo"]
)


#Pagina1

if pagina == "Vai atrasar?":

    st.title("✈️ Vai atrasar?")
    st.write(
        "Informe os dados do voo para estimar a probabilidade de atraso."
    )

    if not METRICAS_PATH.exists():
        st.error("Arquivo models/metricas.json não encontrado.")

    elif not MODEL_PATH.exists():
        st.info(
            "O modelo ainda não está disponível. "
            "Aguarde a conclusão da modelagem e a geração de "
            "models/modelo.joblib."
        )

    else:
        metricas = load_metricas()
        modelo = load_model()

        # Formulário
        with st.form("form_previsao"):
            companhia = st.selectbox(
                "Companhia aérea",
                metricas["companhias"]
            )

            destino = st.selectbox(
                "Destino",
                metricas["destinos"]
            )

            data = st.date_input(
                "Data prevista do voo"
            )

            hora = st.time_input(
                "Hora prevista do voo"
            )

            enviar = st.form_submit_button(
                "Prever atraso"
            )

        # Processamento da previsão
        if enviar:

            #data e hora
            partida_prevista = datetime.combine(data, hora)

            entrada = pd.DataFrame([{
                "empresa_aerea": companhia,
                "aerodromo_destino": destino,
                "partida_prevista": partida_prevista
            }])

            entrada = criar_features(entrada)

            # Pega so as colunas utilizadas no treinamento
            colunas = metricas["colunas"]
            X = entrada[colunas]

            probabilidades = modelo.predict_proba(X)[0]

            classes = list(modelo.classes_)
            indice_atraso = classes.index(1)

            probabilidade = probabilidades[indice_atraso]

            # Decisão pelo limiar definido na modelagem
            limiar = metricas["limiar"]
            atrasara = probabilidade >= limiar

            st.divider()
            st.subheader("Resultado da previsão")

            st.metric(
                "Probabilidade de atraso",
                f"{probabilidade:.1%}"
            )

            st.progress(float(probabilidade))

            st.caption(
                f"Limiar de decisão: {limiar:.0%}"
            )

            if atrasara:
                st.error(
                    "O modelo indica risco de atraso para este voo."
                )
            else:
                st.success(
                    "O modelo não identificou risco de atraso "
                    "acima do limiar estabelecido."
                )

            st.caption(
                "Esta é uma estimativa estatística, não uma "
                "confirmação de que o voo atrasará."
            )


# PÁGINA 2: Panomara: Tem que fazer ainda


elif pagina == "Panorama":

    st.title("Panorama")

    # TODO (P3): gráficos da exploração salvos em figures/


# PÁGINA 3: Sobre o modelo



else:

    st.title("Sobre o modelo")

    # TODO (P3): métricas vs baseline e limitações

