
"""App Streamlit: previsão de atraso de voos partindo de Natal (SBSG)."""

import json
import sys
from datetime import date, datetime
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

# Permite importar módulos de src/
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.features import criar_features


# Caminhos
MODEL_PATH = ROOT / "models" / "modelo.joblib"
METRICAS_PATH = ROOT / "models" / "metricas.json"


st.set_page_config(
    page_title="Voos Natal: vai atrasar?",
    page_icon="✈️"
)


# ==========================================
# CARREGAMENTO DOS ARQUIVOS
# ==========================================

@st.cache_data
def load_metricas():
    with open(METRICAS_PATH, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


def formatar_percentual(valor):
    """Formata um percentual no padrão brasileiro."""
    return f"{valor * 100:.1f}".replace(".", ",") + "%"


def encontrar_faixa_risco(score, faixas):
    """
    Localiza a faixa histórica correspondente à saída do classificador.

    Os intervalos são fechados à esquerda e abertos à direita,
    exceto a última faixa, que também inclui o valor 1.
    """
    for faixa in faixas:
        dentro = (
            score >= faixa["de"]
            and (
                score < faixa["ate"]
                or faixa["ate"] == 1.0
                and score <= 1.0
            )
        )

        if dentro:
            return faixa

    return None


# ==========================================
# NAVEGAÇÃO
# ==========================================

pagina = st.sidebar.radio(
    "Página",
    ["Vai atrasar?", "Panorama", "Sobre o modelo"]
)


# ==========================================
# PÁGINA 1: VAI ATRASAR?
# ==========================================

if pagina == "Vai atrasar?":

    st.title("✈️ Vai atrasar?")

    st.write(
        "Informe os dados do voo para consultar a estimativa "
        "histórica de risco de atraso."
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

        # Companhias disponíveis no JSON
        companhias = list(metricas["rotas"].keys())

        with st.form("form_previsao"):

            companhia = st.selectbox(
                "Companhia aérea",
                companhias,
                format_func=lambda x: x
            )

            # Destinos existentes para a companhia selecionada
            destinos = list(metricas["rotas"][companhia].keys())

            destino = st.selectbox(
                "Destino",
                destinos
            )

            # Quantidade de voos da rota no treinamento
            quantidade_rota = metricas["rotas"][companhia][destino]

            # Quantidade total de voos da companhia
            quantidade_companhia = sum(
                metricas["rotas"][companhia].values()
            )

            data = st.date_input(
                "Data prevista do voo",
                value=date.today(),
                min_value=date.today()
            )

            hora = st.time_input(
                "Hora prevista do voo"
            )

            enviar = st.form_submit_button(
                "Consultar risco de atraso"
            )

        # Avisos sobre a quantidade de dados
        if quantidade_companhia < 30:

            st.warning(
                f"Atenção: a companhia {companhia} possui apenas "
                f"{quantidade_companhia} voos no conjunto de treinamento. "
                "A estimativa pode ser pouco representativa."
            )

        elif quantidade_rota < 30:

            st.warning(
                f"Atenção: esta rota possui apenas "
                f"{quantidade_rota} voos no treinamento. "
                "A estimativa pode ser pouco representativa."
            )

        # ==================================
        # PROCESSAMENTO DA PREVISÃO
        # ==================================

        if enviar:

            partida_prevista = datetime.combine(data, hora)

            # DataFrame com os dados informados
            entrada = pd.DataFrame([{
                "empresa_aerea": companhia,
                "aerodromo_destino": destino,
                "partida_prevista": partida_prevista
            }])

            # Engenharia de atributos
            entrada = criar_features(entrada)

            # Seleciona as colunas esperadas pelo modelo
            colunas = metricas["colunas"]
            X = entrada[colunas]

            # Saída do classificador
            probabilidades = modelo.predict_proba(X)[0]

            classes = list(modelo.classes_)
            indice_atraso = classes.index(1)

            score = float(probabilidades[indice_atraso])

            # Decisão pelo limiar
            limiar = metricas["limiar"]
            atrasara = score >= limiar

            # Consulta à faixa histórica correspondente
            faixa = encontrar_faixa_risco(
                score,
                metricas["faixas_risco"]
            )

            st.divider()
            st.subheader("Resultado da análise")

            if faixa is None:

                st.error(
                    "Não foi possível encontrar uma faixa histórica "
                    "para a classificação deste voo."
                )

            else:

                taxa_historica = faixa["taxa_atraso"]

                st.metric(
                    "Taxa histórica de atraso da faixa",
                    formatar_percentual(taxa_historica)
                )

                st.progress(float(taxa_historica))

                st.caption(
                    f"Faixa do classificador: "
                    f"{formatar_percentual(faixa['de'])} a "
                    f"{formatar_percentual(faixa['ate'])}."
                )

                st.caption(
                    f"Essa faixa contém {faixa['voos']:,} voos "
                    "na base histórica."
                )

            # Resultado da classificação
            if atrasara:

                st.error(
                    "O modelo classificou este voo acima do "
                    "limiar de risco estabelecido."
                )

            else:

                st.success(
                    "O modelo classificou este voo abaixo do "
                    "limiar de risco estabelecido."
                )

            st.caption(
                f"Limiar de classificação: {formatar_percentual(limiar)}."
            )

            st.caption(
                "A taxa apresentada representa a frequência histórica "
                "de atrasos na faixa correspondente. Não é uma "
                "probabilidade individual calibrada nem uma garantia "
                "de que o voo irá atrasar."
            )


# ==========================================
# PÁGINA 2: PANORAMA
# ==========================================

elif pagina == "Panorama":

    st.title("Panorama")

    st.info(
        "Esta página ainda está em desenvolvimento. "
        "As figuras da exploração serão adicionadas posteriormente."
    )


# ==========================================
# PÁGINA 3: SOBRE O MODELO
# ==========================================

else:

    st.title("Sobre o modelo")

    st.info(
        "Esta página ainda está em desenvolvimento. "
        "As métricas, gráficos e limitações serão apresentados aqui."
    )
