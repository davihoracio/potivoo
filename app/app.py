"""App Streamlit: previsão de atraso de voos partindo de Natal (SBSG)."""

import json
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import joblib
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from src.features import criar_features

MODEL_PATH = ROOT / "models" / "modelo.joblib"
METRICAS_PATH = ROOT / "models" / "metricas.json"
FIGURES_PATH = ROOT / "figures"
LIMITACOES_PATH = ROOT / "docs" / "limitacoes.md"
FUSO_NATAL = ZoneInfo("America/Fortaleza")

st.set_page_config(
    page_title="Voos Natal: vai atrasar?",
    page_icon="✈️",
    layout="wide"
)


@st.cache_data
def load_metricas():
    with open(METRICAS_PATH, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


def formatar_percentual(valor):
    """Formata percentuais no padrão brasileiro."""
    return f"{valor * 100:.1f}".replace(".", ",") + "%"


def formatar_decimal(valor):
    """Formata números decimais no padrão brasileiro."""
    return f"{valor:.3f}".replace(".", ",")


def formatar_score(valor):
    """Formata scores do classificador, que não são probabilidades."""
    return f"{valor:.2f}".replace(".", ",")


def formatar_inteiro(valor):
    """Formata inteiros com separador de milhar brasileiro."""
    return f"{valor:,}".replace(",", ".")


def formatar_data(texto_iso):
    """Converte uma data AAAA-MM-DD para DD/MM/AAAA."""
    return date.fromisoformat(texto_iso).strftime("%d/%m/%Y")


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
                or (faixa["ate"] == 1.0 and score <= 1.0)
            )
        )
        if dentro:
            return faixa

    return None


def mostrar_figura(nome, titulo, interpretacao):
    """Exibe uma figura e sua interpretação."""
    caminho = FIGURES_PATH / nome

    if caminho.exists():
        st.image(str(caminho), caption=titulo, width="stretch")
        st.markdown(f"**Interpretação:** {interpretacao}")
    else:
        st.warning(f"Figura não encontrada: {nome}")


# navegação do app


pagina = st.sidebar.radio(
    "Navegação",
    ["Vai atrasar?", "Panorama", "Sobre o modelo"]
)


# Página principal: Vai atrasar?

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

        companhia = st.selectbox(
            "Companhia aérea",
            list(metricas["rotas"].keys())
        )

        destinos = list(metricas["rotas"][companhia].keys())

        destino = st.selectbox(
            "Destino",
            destinos
        )

        quantidade_rota = metricas["rotas"][companhia][destino]

        quantidade_companhia = sum(
            metricas["rotas"][companhia].values()
        )

        agora = datetime.now(FUSO_NATAL)

        with st.form("form_previsao"):

            data = st.date_input(
                "Data prevista do voo",
                value=agora.date(),
                min_value=agora.date(),
                key="data_voo"
            )

            hora = st.time_input(
                "Hora prevista do voo",
                value=agora.time().replace(second=0, microsecond=0),
                key="hora_voo"
            )

            enviar = st.form_submit_button("Consultar chance de atraso")

        if quantidade_companhia < 30:
            st.warning(
                f"A companhia {companhia} possui apenas "
                f"{quantidade_companhia} voos no treinamento. "
                "A estimativa pode ser pouco representativa."
            )

        elif quantidade_rota < 30:
            st.warning(
                f"Esta rota possui apenas {quantidade_rota} voos "
                "no treinamento. A estimativa pode ser pouco representativa."
            )

        if enviar:

            partida_prevista = datetime.combine(data, hora)

            entrada = pd.DataFrame([{
                "empresa_aerea": companhia,
                "aerodromo_destino": destino,
                "partida_prevista": partida_prevista
            }])

            entrada = criar_features(entrada)

            X = entrada[metricas["colunas"]]

            probabilidades = modelo.predict_proba(X)[0]

            classes = list(modelo.classes_)
            indice_atraso = classes.index(1)

            score = float(probabilidades[indice_atraso])

            limiar = metricas["limiar"]
            atrasara = score >= limiar

            faixa = encontrar_faixa_risco(
                score,
                metricas["faixas_risco"]
            )

            st.divider()
            st.subheader("Resultado da análise")

            if faixa is None:
                st.error("Não foi encontrada uma faixa histórica correspondente.")
            else:

                taxa_historica = faixa["taxa_atraso"]

                st.metric(
                    "Taxa histórica de atraso da faixa",
                    formatar_percentual(taxa_historica)
                )

                st.progress(float(taxa_historica))

                st.caption(
                    f"Faixa do classificador: "
                    f"{formatar_score(faixa['de'])} a "
                    f"{formatar_score(faixa['ate'])}."
                )

                st.caption(
                    "Quantidade de voos nessa faixa: "
                    f"{formatar_inteiro(faixa['voos'])}"
                )

            if atrasara:
                st.error(
                    "O modelo classificou este voo acima do limiar de risco."
                )
            else:
                st.success(
                    "O modelo classificou este voo abaixo do limiar de risco."
                )

            st.caption(
                f"Limiar de classificação: {formatar_score(limiar)}."
            )

            st.caption(
                "A taxa apresentada representa a frequência histórica "
                "de atrasos na faixa correspondente. Não é uma probabilidade "
                "individual calibrada nem uma garantia de atraso."
            )


# Segunda página: Panorama.

elif pagina == "Panorama":

    st.title("Panorama dos atrasos")

    st.write(
        "Explore as características dos atrasos nos voos que partem "
        "do Aeroporto Internacional de Natal."
    )

    if not FIGURES_PATH.exists():
        st.error("A pasta figures/ não foi encontrada.")

    else:

        st.header("Distribuição dos atrasos")

        mostrar_figura(
            "02_distribuicao_atraso_minutos.png",
            "Distribuição do tempo de atraso",
            "O gráfico apresenta a distribuição dos minutos de atraso, "
            "permitindo observar como esses tempos se concentram e variam."
        )

        st.divider()
        st.header("Atrasos por companhia e destino")

        col1, col2 = st.columns(2)

        with col1:
            mostrar_figura(
                "02_taxa_atraso_por_companhia.png",
                "Taxa de atraso por companhia aérea",
                "Permite comparar a frequência de atrasos entre as "
                "companhias que operam voos partindo de Natal."
            )

        with col2:
            mostrar_figura(
                "02_taxa_atraso_por_destino.png",
                "Taxa de atraso por destino",
                "Permite observar como a frequência de atrasos varia "
                "entre os diferentes destinos."
            )

        st.divider()
        st.header("Variação temporal")

        col1, col2 = st.columns(2)

        with col1:
            mostrar_figura(
                "02_taxa_atraso_por_dia_semana.png",
                "Taxa de atraso por dia da semana",
                "Compara a ocorrência de atrasos entre os dias da semana, "
                "permitindo investigar possíveis padrões semanais."
            )

        with col2:
            mostrar_figura(
                "02_taxa_atraso_por_hora.png",
                "Taxa de atraso por hora",
                "Apresenta a variação da taxa de atraso ao longo das horas "
                "do dia, possibilitando investigar padrões horários."
            )

        col1, col2 = st.columns(2)

        with col1:
            mostrar_figura(
                "02_taxa_atraso_por_mes.png",
                "Taxa de atraso por mês",
                "Permite investigar variações mensais na frequência "
                "de atrasos ao longo do período analisado."
            )


# Página "Sobre o modelo"

else:

    st.title("Sobre o modelo")

    st.write(
        "Conheça o classificador utilizado, seu desempenho nos dados "
        "de teste e suas principais limitações."
    )

    if not METRICAS_PATH.exists():
        st.error("Arquivo models/metricas.json não encontrado.")

    else:

        metricas = load_metricas()

        teste = metricas["teste"]
        baseline = teste["baseline"]
        modelo = teste["modelo"]


        st.header("Modelo utilizado")

        st.markdown(f"**Algoritmo:** {metricas['modelo']}")

        st.markdown(
            f"**Limiar de classificação:** "
            f"{formatar_score(metricas['limiar'])}"
        )

        treino = metricas["periodo_treino"]
        periodo_teste = metricas["periodo_teste"]

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Voos no treinamento",
                formatar_inteiro(treino["voos"])
            )
            st.caption(
                f"Período: {formatar_data(treino['inicio'])} até "
                f"{formatar_data(treino['fim'])}"
            )

        with col2:
            st.metric(
                "Voos no teste",
                formatar_inteiro(periodo_teste["voos"])
            )
            st.caption(
                f"Período: {formatar_data(periodo_teste['inicio'])} "
                f"até {formatar_data(periodo_teste['fim'])}"
            )

        st.divider()

        # Comparação com baseline

        st.header("Desempenho no conjunto de teste")

        st.write(
            "O baseline é um classificador de referência que sempre "
            "prevê a classe mais frequente. A comparação permite avaliar "
            "se o modelo consegue identificar atrasos além dessa referência."
        )

        tabela = pd.DataFrame(
            {
                "Baseline": baseline,
                "Modelo": modelo
            }
        )

        tabela = tabela.loc[
            ["f1", "precisao", "recall", "pr_auc"]
        ]

        tabela.index = [
            "F1-score",
            "Precisão",
            "Recall",
            "PR-AUC"
        ]

        tabela = tabela.rename_axis("Métrica")

        st.dataframe(
            tabela.style.format(formatar_decimal),
            width="stretch"
        )

        st.caption(
            "Valores calculados no conjunto de teste e carregados "
            "diretamente de models/metricas.json."
        )

        st.divider()

        # Matriz de confusão

        st.header("Matriz de confusão")

        matriz = modelo["matriz_confusao"]

        matriz_df = pd.DataFrame(
            matriz,
            index=["Real: não atrasou", "Real: atrasou"],
            columns=["Previsto: não atrasou", "Previsto: atrasou"]
        )

        st.write(
            "A matriz mostra a quantidade de previsões corretas e "
            "incorretas para cada classe."
        )

        st.dataframe(
            matriz_df,
            width="stretch"
        )

        mostrar_figura(
            "03_matriz_confusao.png",
            "Matriz de confusão do modelo",
            "A diagonal principal representa as classificações corretas. "
            "Os demais valores representam erros de classificação."
        )

        st.divider()

        # Importância das variáveis

        st.header("Importância das variáveis")

        mostrar_figura(
            "03_importancia_variaveis.png",
            "Importância das variáveis utilizadas",
            "Importância por permutação: a queda no PR-AUC do conjunto "
            "de teste quando os valores de cada variável são embaralhados. "
            "Quanto maior a queda, mais o modelo depende da variável."
        )

        st.divider()

        # Análise dos erros

        st.header("Análise dos erros")

        st.write(
            "Os gráficos abaixo permitem investigar como os erros "
            "de classificação se distribuem entre diferentes grupos."
        )

        col1, col2 = st.columns(2)

        with col1:
            mostrar_figura(
                "03_erros_por_companhia.png",
                "Erros por companhia",
                "Permite comparar a distribuição dos erros entre "
                "as companhias aéreas."
            )

        with col2:
            mostrar_figura(
                "03_erros_por_destino.png",
                "Erros por destino",
                "Permite investigar se determinados destinos apresentam "
                "maior concentração de erros."
            )

        col1, col2 = st.columns(2)

        with col1:
            mostrar_figura(
                "03_erros_por_mes.png",
                "Erros por mês",
                "Permite observar a distribuição dos erros ao longo "
                "dos meses analisados."
            )

        with col2:
            mostrar_figura(
                "03_erros_por_faixa_horaria.png",
                "Erros por faixa horária",
                "Permite investigar possíveis diferenças nos erros "
                "conforme o horário dos voos."
            )

        st.divider()


        st.header("Limitações do modelo")

        if LIMITACOES_PATH.exists():

            limitacoes = LIMITACOES_PATH.read_text(encoding="utf-8")

            # O título do documento repetiria o cabeçalho da seção.
            if limitacoes.startswith("# "):
                limitacoes = limitacoes.split("\n", 1)[1]

            st.markdown(limitacoes)

        else:

            st.warning(
                "O arquivo docs/limitacoes.md ainda não foi encontrado. "
                "Adicione o documento para apresentar as limitações "
                "do modelo nesta página."
            )
