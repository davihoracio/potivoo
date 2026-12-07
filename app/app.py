"""App Streamlit: previsão de atraso de voos partindo de Natal (SBSG)."""

import base64
import json
import sys
from datetime import date, datetime
from html import escape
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

COMPANHIAS = {
    "AZU": "Azul",
    "GLO": "Gol",
    "HFY": "Hi Fly",
    "JES": "JetSMART",
    "TAM": "LATAM",
    "TAP": "TAP Air Portugal",
}

AERODROMOS = {
    "LPPR": "Porto",
    "LPPT": "Lisboa",
    "SABE": "Buenos Aires · Aeroparque",
    "SAEZ": "Buenos Aires · Ezeiza",
    "SBBE": "Belém",
    "SBBR": "Brasília",
    "SBCF": "Belo Horizonte · Confins",
    "SBDN": "Presidente Prudente",
    "SBEG": "Manaus",
    "SBFN": "Fernando de Noronha",
    "SBFZ": "Fortaleza",
    "SBGL": "Rio de Janeiro · Galeão",
    "SBGR": "São Paulo · Guarulhos",
    "SBKP": "Campinas · Viracopos",
    "SBMO": "Maceió",
    "SBRF": "Recife",
    "SBRP": "Ribeirão Preto",
    "SBSP": "São Paulo · Congonhas",
    "SBSR": "São José do Rio Preto",
    "SBSV": "Salvador",
    "SBUL": "Uberlândia",
    "SUMU": "Montevidéu",
}

DIAS_SEMANA = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]

MESES = [
    "jan", "fev", "mar", "abr", "mai", "jun",
    "jul", "ago", "set", "out", "nov", "dez",
]

ESTILO = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Anton&family=Archivo:ital,wght@0,400..900;1,400..900&family=Inter:wght@400;600;700&display=swap');

:root {
  --pv-bg: #F2F4F7;
  --pv-alt: #E6ECF2;
  --pv-card: #FBFCFD;
  --pv-ink: #15181E;
  --pv-grey: #7A8492;
  --pv-body: #4A5361;
  --pv-muted: #5F6875;
  --pv-ghost: #E1E6EC;
  --pv-blue: #1F5FD6;
  --pv-sky: #A8C5DD;
  --pv-line: #D8DEE6;
  --pv-warn: #B4430F;
  --pv-shadow: 0 10px 28px rgba(21, 24, 30, 0.07);
}

[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"] { display: none; }
/* o cabeçalho fixo do Streamlit tem 60px e, no Cloud, a barra de ferramentas
   ocupa toda a largura: o conteúdo começa abaixo dele para não bloquear cliques */
.stMainBlockContainer { max-width: 1240px; padding: 4.75rem 2.5rem 3rem; }

/* barra superior */
.pv-logo {
  font-family: 'Archivo', Arial, sans-serif; font-size: 24px; font-weight: 900;
  font-style: italic; letter-spacing: 0.5px; color: var(--pv-ink); margin: 0;
}
.pv-pill-wrap { display: flex; justify-content: flex-end; }
.pv-pill {
  display: inline-block; background: var(--pv-ink); color: var(--pv-bg);
  font-size: 13px; font-weight: 600; letter-spacing: 1px; text-transform: uppercase;
  padding: 9px 20px; border-radius: 999px; margin: 0;
}
.st-key-nav [data-testid="stPageLink-NavLink"] { background: transparent; padding: 10px 14px; }
.st-key-nav [data-testid="stPageLink-NavLink"] p {
  font-size: 14px; font-weight: 600; letter-spacing: 1px; text-transform: uppercase;
  color: #8A93A0;
}
.st-key-nav [data-testid="stPageLink-NavLink"]:hover p,
.st-key-nav [class*="st-key-ativo-"] [data-testid="stPageLink-NavLink"] p { color: var(--pv-ink); }

/* abertura de cada página */
.pv-hero { position: relative; overflow: hidden; padding: 24px 0 12px; }
.pv-hero > * { position: relative; z-index: 1; }
.pv-hero > .pv-ghost {
  position: absolute; right: -8px; top: 0; z-index: 0;
  font-family: 'Anton', 'Archivo', Impact, sans-serif; font-size: clamp(120px, 21vw, 280px);
  line-height: 0.9; letter-spacing: 3px; text-transform: uppercase; color: var(--pv-ghost);
  white-space: nowrap; pointer-events: none; user-select: none;
}
.pv-hero > .pv-plane { position: absolute; right: 12px; top: 8px; width: min(36vw, 400px); height: auto; }
.pv-eyebrow {
  font-size: 13px; font-weight: 600; letter-spacing: 6px; text-transform: uppercase;
  color: var(--pv-muted); margin: 0 0 14px;
}
.pv-h1, .pv-h2 {
  font-family: 'Archivo', Arial, sans-serif; font-weight: 900; text-transform: uppercase;
  color: var(--pv-ink); margin: 0;
}
.pv-h1 { font-size: clamp(54px, 7.6vw, 100px); line-height: 0.95; letter-spacing: -1.5px; }
.pv-h2 { font-size: clamp(32px, 4.4vw, 54px); line-height: 1; letter-spacing: -1px; }
.pv-g { color: var(--pv-grey); }
.pv-lead { font-size: 19px; line-height: 1.45; color: var(--pv-body); max-width: 560px; margin: 20px 0 0; }

/* seções */
.pv-secao { margin: 40px 0 4px; }
.pv-secao .pv-eyebrow { margin-bottom: 10px; }
.pv-secao .pv-h2 { font-size: clamp(26px, 3.2vw, 38px); }
.pv-small { font-size: 14px; line-height: 1.45; color: var(--pv-muted); margin: 0; }

/* barra de busca de voo */
.st-key-barra {
  background: var(--pv-card); border-radius: 32px; box-shadow: 0 16px 40px rgba(21, 24, 30, 0.10);
  padding: 20px 22px 22px 28px; margin-top: 12px;
}
.st-key-barra [data-testid="stWidgetLabel"] p {
  font-size: 12px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: var(--pv-ink);
}
.st-key-barra [data-testid="stFormSubmitButton"] button { min-height: 44px; }
.st-key-barra [data-testid="stFormSubmitButton"] button p {
  font-size: 14px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase;
}

/* cartões */
.pv-card {
  background: var(--pv-card); border-radius: 24px; box-shadow: var(--pv-shadow);
  padding: 22px 26px; box-sizing: border-box; height: 100%;
}
.pv-card .pv-k {
  font-size: 12px; font-weight: 700; letter-spacing: 2.5px; text-transform: uppercase;
  color: var(--pv-blue); margin: 0 0 8px;
}
.pv-card .pv-v { font-size: 17px; line-height: 1.45; color: var(--pv-ink); margin: 0; }
.pv-card.warn .pv-k, .pv-card.warn .pv-big { color: var(--pv-warn); }
.pv-card.dark { background: var(--pv-ink); }
.pv-card.dark .pv-k { color: var(--pv-sky); }
.pv-card.dark .pv-v { color: var(--pv-bg); }
.pv-veredito {
  font-family: 'Archivo', Arial, sans-serif; font-size: 30px; font-weight: 900; line-height: 1.05;
  text-transform: uppercase; color: var(--pv-ink); margin: 0 0 18px;
}
.pv-card.dark .pv-veredito { color: var(--pv-bg); }
.pv-big {
  font-family: 'Archivo', Arial, sans-serif; font-size: clamp(40px, 4.6vw, 58px); font-weight: 900;
  line-height: 1; letter-spacing: -1px; color: var(--pv-ink); margin: 0 0 6px;
}
.pv-big.blue { color: var(--pv-blue); }
.pv-card.dark .pv-big { color: var(--pv-bg); }
.pv-lbl { font-size: 15px; line-height: 1.4; color: var(--pv-body); margin: 0; }
.pv-card.dark .pv-lbl { color: #C3CBD6; }
.pv-meta {
  font-size: 13px; line-height: 1.5; color: var(--pv-muted); margin: 14px 0 0;
  padding-top: 12px; border-top: 1px solid var(--pv-line);
}
.pv-card.dark .pv-meta { color: #8D97A6; border-top-color: #2A303A; }

/* grades */
.pv-grid { display: grid; gap: 16px; }
.pv-grid.c2 { grid-template-columns: repeat(2, 1fr); }
.pv-grid.c3 { grid-template-columns: repeat(3, 1fr); }
.pv-grid.c4 { grid-template-columns: repeat(4, 1fr); }
.pv-stat .pv-big { font-size: clamp(36px, 4.4vw, 60px); }

/* escada das faixas de risco */
.pv-escada { display: flex; gap: 10px; align-items: flex-end; margin-top: 14px; }
.pv-degrau { flex: 1; min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 6px; }
.pv-degrau .tag {
  font-size: 10px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; color: #FFFFFF;
  background: var(--pv-blue); padding: 3px 8px; border-radius: 999px; margin: 0; visibility: hidden;
  white-space: nowrap;
}
.pv-degrau .r { font-family: 'Archivo', Arial, sans-serif; font-size: 17px; font-weight: 800; color: var(--pv-ink); margin: 0; }
.pv-degrau .b { width: 100%; border-radius: 14px; background: var(--pv-sky); }
.pv-degrau .s { font-size: 12px; color: var(--pv-muted); margin: 0; text-align: center; }
.pv-degrau.on .b { background: var(--pv-ink); }
.pv-degrau.on .s { color: var(--pv-ink); font-weight: 700; }
.pv-degrau.voce .tag { visibility: visible; }
.pv-degrau.voce .r { color: var(--pv-blue); }
.pv-degrau.voce .b { background: var(--pv-blue); }

/* linha do tempo treino/teste */
.pv-linha { display: flex; gap: 8px; margin-top: 8px; }
.pv-seg { border-radius: 22px; padding: 18px 22px; }
.pv-seg.treino { flex: 4; background: var(--pv-sky); }
.pv-seg.teste { flex: 1; min-width: 170px; background: var(--pv-ink); }
.pv-seg .t {
  font-family: 'Archivo', Arial, sans-serif; font-size: 17px; font-weight: 800;
  text-transform: uppercase; color: var(--pv-ink); margin: 0 0 4px;
}
.pv-seg p { font-size: 14px; line-height: 1.4; color: var(--pv-ink); margin: 0; }
.pv-seg.teste .t, .pv-seg.teste p { color: var(--pv-bg); }

/* figuras */
[class*="st-key-fig-"] {
  background: #FFFFFF; border-radius: 24px; box-shadow: var(--pv-shadow); padding: 18px 20px 20px;
}
.pv-cap { font-size: 15px; font-weight: 600; line-height: 1.3; color: var(--pv-ink); margin: 0; }
.pv-fig-txt { font-size: 14px; line-height: 1.45; color: var(--pv-body); margin: 0; }

/* rodapé */
.pv-rodape {
  display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap;
  margin-top: 44px; padding-top: 16px; border-top: 1px solid var(--pv-line);
}
.pv-rodape p { font-size: 13px; color: var(--pv-muted); margin: 0; }

@media (max-width: 900px) {
  .stMainBlockContainer { padding: 4.5rem 1.1rem 2rem; }
  .pv-hero > .pv-plane { display: none; }
  .pv-grid.c3, .pv-grid.c4 { grid-template-columns: repeat(2, 1fr); }
  .st-key-barra { padding: 16px 18px; }
}
@media (max-width: 640px) {
  .pv-pill-wrap { display: none; }
  .st-key-nav { gap: 0; }
  .st-key-nav [data-testid="stPageLink-NavLink"] { padding: 10px 8px; }
  .st-key-nav [data-testid="stPageLink-NavLink"] p { font-size: 12px; }
  .pv-eyebrow { letter-spacing: 4px; }
  .pv-linha { flex-direction: column; }
  .pv-seg.teste { min-width: 0; }
}
@media (max-width: 560px) {
  .pv-grid.c3 { grid-template-columns: 1fr; }
  .pv-grid.c2, .pv-grid.c4 { grid-template-columns: repeat(2, 1fr); gap: 10px; }
  .pv-card { padding: 18px 18px; }
  .pv-stat .pv-big { font-size: 34px; }
  .pv-escada { gap: 5px; }
  .pv-degrau .r { font-size: 13px; }
  .pv-degrau .s { font-size: 10px; }
}
</style>
"""

AVIAO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 620">'
    '<defs><filter id="pv-sombra" x="-20%" y="-20%" width="140%" height="140%">'
    '<feDropShadow dx="0" dy="18" stdDeviation="18" flood-color="#15181E" flood-opacity="0.18"/>'
    '</filter><linearGradient id="pv-corpo" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#E9EDF2"/><stop offset="0.5" stop-color="#FFFFFF"/>'
    '<stop offset="1" stop-color="#DCE2E9"/></linearGradient></defs>'
    '<path d="M10 600 C 160 520, 260 470, 360 380" fill="none" stroke="#A8C5DD" stroke-width="5" '
    'stroke-dasharray="4 18" stroke-linecap="round"/>'
    '<circle cx="14" cy="598" r="12" fill="#1F5FD6"/>'
    '<circle cx="14" cy="598" r="30" fill="none" stroke="#1F5FD6" stroke-width="3" opacity="0.35"/>'
    '<g transform="translate(470 290) rotate(48) translate(-300 -300)" filter="url(#pv-sombra)">'
    '<path d="M274 230 L40 350 L40 384 L274 326 Z" fill="url(#pv-corpo)" stroke="#C9D1DB" stroke-width="2"/>'
    '<path d="M326 230 L560 350 L560 384 L326 326 Z" fill="url(#pv-corpo)" stroke="#C9D1DB" stroke-width="2"/>'
    '<rect x="146" y="282" width="30" height="72" rx="14" fill="#DCE2E9" stroke="#C9D1DB" stroke-width="2"/>'
    '<rect x="424" y="282" width="30" height="72" rx="14" fill="#DCE2E9" stroke="#C9D1DB" stroke-width="2"/>'
    '<path d="M282 470 L196 524 L196 546 L286 524 Z" fill="url(#pv-corpo)" stroke="#C9D1DB" stroke-width="2"/>'
    '<path d="M318 470 L404 524 L404 546 L314 524 Z" fill="url(#pv-corpo)" stroke="#C9D1DB" stroke-width="2"/>'
    '<path d="M300 30 C320 30 328 64 328 110 L328 470 C328 504 316 546 300 570 C284 546 272 504 272 470 '
    'L272 110 C272 64 280 30 300 30 Z" fill="url(#pv-corpo)" stroke="#C9D1DB" stroke-width="2"/>'
    '<path d="M288 70 C292 58 308 58 312 70 L310 84 C304 80 296 80 290 84 Z" fill="#15181E"/>'
    '</g></svg>'
)

# O st.html remove <svg>; como imagem em data URI, o desenho passa pelo sanitizador.
AVIAO_IMG = (
    '<img class="pv-plane" alt="" src="data:image/svg+xml;base64,'
    + base64.b64encode(AVIAO_SVG.encode()).decode()
    + '">'
)

st.set_page_config(
    page_title="PotiVoo · Vai atrasar?",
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


def formatar_mes_ano(texto_iso):
    """Converte uma data AAAA-MM-DD para mês/ano abreviado (ex.: ago/2026)."""
    data = date.fromisoformat(texto_iso)
    return f"{MESES[data.month - 1]}/{data.year}"


def nome_companhia(codigo):
    nome = COMPANHIAS.get(codigo)
    return f"{nome} ({codigo})" if nome else codigo


def nome_aerodromo(codigo):
    nome = AERODROMOS.get(codigo)
    return f"{nome} ({codigo})" if nome else codigo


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


def prever_score(modelo, metricas, companhia, destino, partida_prevista):
    """Devolve a pontuação do classificador para a classe 'atrasou'."""
    entrada = pd.DataFrame([{
        "empresa_aerea": companhia,
        "aerodromo_destino": destino,
        "partida_prevista": partida_prevista
    }])

    entrada = criar_features(entrada)
    X = entrada[metricas["colunas"]]

    probabilidades = modelo.predict_proba(X)[0]
    indice_atraso = list(modelo.classes_).index(1)

    return float(probabilidades[indice_atraso])


def abertura(eyebrow, titulo, titulo_cinza, fantasma, lead=None, nivel="h2", extra=""):
    """Bloco de abertura no estilo dos slides: palavra ao fundo, etiqueta e título em duas cores."""
    classe = "pv-h1" if nivel == "h1" else "pv-h2"
    texto_lead = f'<p class="pv-lead">{lead}</p>' if lead else ""
    st.html(
        '<div class="pv-hero">'
        f'<p class="pv-ghost" aria-hidden="true">{fantasma}</p>'
        f"{extra}"
        f'<p class="pv-eyebrow">{eyebrow}</p>'
        f'<p class="{classe}">{titulo}<br><span class="pv-g">{titulo_cinza}</span></p>'
        f"{texto_lead}"
        "</div>"
    )


def secao(eyebrow, titulo, titulo_cinza=""):
    cinza = f' <span class="pv-g">{titulo_cinza}</span>' if titulo_cinza else ""
    st.html(
        '<div class="pv-secao">'
        f'<p class="pv-eyebrow">{eyebrow}</p>'
        f'<p class="pv-h2">{titulo}{cinza}</p>'
        "</div>"
    )


def cartao(rotulo, texto, estilo=""):
    return (
        f'<div class="pv-card {estilo}">'
        f'<p class="pv-k">{rotulo}</p><p class="pv-v">{texto}</p>'
        "</div>"
    )


def numero(valor, legenda, estilo="", destaque=""):
    return (
        f'<div class="pv-card pv-stat {estilo}">'
        f'<p class="pv-big {destaque}">{valor}</p><p class="pv-lbl">{legenda}</p>'
        "</div>"
    )


def rodape(esquerda, direita=""):
    st.html(
        '<div class="pv-rodape">'
        f"<p>{esquerda}</p><p>{direita}</p>"
        "</div>"
    )


def mostrar_figura(nome, titulo, interpretacao):
    """Exibe uma figura num cartão branco, com título e a leitura do gráfico."""
    caminho = FIGURES_PATH / nome

    with st.container(key=f"fig-{caminho.stem}", gap="small"):
        st.html(f'<p class="pv-cap">{titulo}</p>')

        if caminho.exists():
            st.image(str(caminho), width="stretch")
        else:
            st.warning(f"Figura não encontrada: {nome}")

        st.html(f'<p class="pv-fig-txt">{interpretacao}</p>')


def escada_faixas(faixas, limiar, faixa_do_voo=None):
    """Barras com a taxa real de atraso por faixa de pontuação, como no slide do app."""
    maior_taxa = max(faixa["taxa_atraso"] for faixa in faixas)
    degraus = []

    for indice, faixa in enumerate(faixas):
        altura = max(18, round(190 * faixa["taxa_atraso"] / maior_taxa))
        classes = ["pv-degrau"]

        if faixa["de"] >= limiar:
            classes.append("on")
        if faixa is faixa_do_voo:
            classes.append("voce")

        if indice == 0:
            intervalo = f"até {formatar_score(faixa['ate'])}"
        else:
            intervalo = f"{formatar_score(faixa['de'])}–{formatar_score(faixa['ate'])}"

        degraus.append(
            f'<div class="{" ".join(classes)}">'
            '<p class="tag">Seu voo</p>'
            f'<p class="r">{formatar_percentual(faixa["taxa_atraso"])}</p>'
            f'<div class="b" style="height:{altura}px"></div>'
            f'<p class="s">{intervalo}</p>'
            "</div>"
        )

    st.html(
        '<p class="pv-small">Taxa real de atraso por faixa de pontuação do modelo '
        "(treino, fora da dobra). Faixas escuras: marcadas como risco.</p>"
        f'<div class="pv-escada">{"".join(degraus)}</div>'
    )


def cabecalho(paginas, atual):
    """Barra superior dos slides: logo, navegação e o selo do aeroporto."""
    logo, menu, selo = st.columns([1.2, 3.6, 1.2], vertical_alignment="center")

    with logo:
        st.html('<p class="pv-logo">POTIVOO</p>')

    with menu:
        with st.container(key="nav", horizontal=True, horizontal_alignment="center", gap="medium"):
            for pagina in paginas:
                ativo = "ativo-" if pagina.url_path == atual.url_path else ""
                with st.container(key=f"{ativo}link-{pagina.url_path or 'inicio'}", width="content"):
                    st.page_link(pagina)

    with selo:
        st.html('<div class="pv-pill-wrap"><p class="pv-pill">Natal · SBSG</p></div>')


# Página principal: Vai atrasar?

def pagina_previsao():
    abertura(
        "Previsão de atraso de voos",
        "Vai",
        "atrasar?",
        "Natal",
        lead=(
            "Descubra, antes do embarque, se um voo saindo de Natal tem risco "
            "de atrasar mais de 15 minutos."
        ),
        nivel="h1",
        extra=AVIAO_IMG,
    )

    if not METRICAS_PATH.exists():
        st.error("Arquivo models/metricas.json não encontrado.")
        return

    if not MODEL_PATH.exists():
        st.info(
            "O modelo ainda não está disponível. "
            "Aguarde a conclusão da modelagem e a geração de "
            "models/modelo.joblib."
        )
        return

    metricas = load_metricas()
    modelo = load_model()
    rotas = metricas["rotas"]
    agora = datetime.now(FUSO_NATAL)

    with st.container(key="barra"):
        col_companhia, col_destino, col_form = st.columns(
            [1, 1.15, 2.2], vertical_alignment="bottom"
        )

        with col_companhia:
            companhia = st.selectbox(
                ":material/flight_takeoff: Companhia",
                sorted(rotas, key=nome_companhia),
                format_func=nome_companhia
            )

        with col_destino:
            destino = st.selectbox(
                ":material/public: Destino",
                sorted(rotas[companhia], key=nome_aerodromo),
                format_func=nome_aerodromo
            )

        with col_form:
            with st.form("form_previsao", border=False):
                col_data, col_hora, col_botao = st.columns(
                    [1.1, 0.9, 1.1], vertical_alignment="bottom"
                )

                with col_data:
                    data = st.date_input(
                        ":material/calendar_month: Data",
                        value=agora.date(),
                        min_value=agora.date(),
                        format="DD/MM/YYYY",
                        key="data_voo"
                    )

                with col_hora:
                    hora = st.time_input(
                        ":material/schedule: Hora prevista",
                        value=agora.time().replace(second=0, microsecond=0),
                        key="hora_voo"
                    )

                with col_botao:
                    enviar = st.form_submit_button(
                        "Vai atrasar?", type="primary", width="stretch"
                    )

    quantidade_rota = rotas[companhia][destino]
    quantidade_companhia = sum(rotas[companhia].values())

    if quantidade_companhia < 30:
        st.warning(
            f"A companhia {companhia} possui apenas "
            f"{quantidade_companhia} voos no treinamento. "
            "A estimativa pode ser pouco representativa.",
            icon=":material/info:"
        )

    elif quantidade_rota < 30:
        st.warning(
            f"Esta rota possui apenas {quantidade_rota} voos "
            "no treinamento. A estimativa pode ser pouco representativa.",
            icon=":material/info:"
        )

    faixas = metricas["faixas_risco"]
    limiar = metricas["limiar"]
    taxa_geral = metricas["periodo_treino"]["taxa_atraso"]
    faixa = None

    col_resultado, col_escada = st.columns([1, 1.5], gap="large")

    with col_resultado:
        if not enviar:
            st.html(cartao(
                "Como funciona",
                "Escolha o voo e clique em <b>Vai atrasar?</b>. O app mostra se o "
                "modelo marca o voo como risco e quantos voos parecidos atrasaram "
                "de fato no histórico."
            ))

        else:
            partida_prevista = datetime.combine(data, hora)
            score = prever_score(modelo, metricas, companhia, destino, partida_prevista)
            faixa = encontrar_faixa_risco(score, faixas)

            if faixa is None:
                st.error("Não foi encontrada uma faixa histórica correspondente.")
            else:
                atrasara = score >= limiar
                taxa = faixa["taxa_atraso"]
                comparacao = "acima" if taxa > taxa_geral else "abaixo"
                quando = (
                    f"{DIAS_SEMANA[partida_prevista.weekday()]}, "
                    f"{partida_prevista:%d/%m/%Y} às {partida_prevista:%H:%M}"
                )

                st.html(
                    f'<div class="pv-card {"dark" if atrasara else ""}">'
                    f'<p class="pv-k">{"Alerta de atraso" if atrasara else "Sem alerta"}</p>'
                    '<p class="pv-veredito">'
                    f'{"Risco acima do limiar" if atrasara else "Risco abaixo do limiar"}'
                    "</p>"
                    f'<p class="pv-big">{formatar_percentual(taxa)}</p>'
                    '<p class="pv-lbl">dos voos com pontuação parecida atrasaram mais de '
                    f"15 min, {comparacao} da média geral de {formatar_percentual(taxa_geral)}."
                    "</p>"
                    '<p class="pv-meta">'
                    f"{escape(nome_companhia(companhia))} · Natal → "
                    f"{escape(nome_aerodromo(destino))}<br>{quando}<br>"
                    f"Pontuação {formatar_score(score)} · limiar {formatar_score(limiar)} · "
                    f"{formatar_inteiro(faixa['voos'])} voos nessa faixa"
                    "</p>"
                    "</div>"
                )

    with col_escada:
        escada_faixas(faixas, limiar, faixa)
        st.html(
            '<p class="pv-small" style="margin-top:14px">A pontuação do modelo não é '
            "probabilidade: a taxa mostrada é a frequência histórica de atrasos na "
            "faixa, não uma garantia de atraso.</p>"
        )

    rodape(
        "Anna Letícia Fernandes Barbosa · Davi Horácio de Souza · "
        "Luiz Henrique Freire de França",
        "Dados abertos da ANAC · VRA"
    )


# Segunda página: Panorama.

def pagina_panorama():
    lead = (
        "Voos regulares partindo do Aeroporto Internacional de Natal, "
        "segundo os dados abertos da ANAC (Voo Regular Ativo)."
    )

    if not METRICAS_PATH.exists():
        abertura("Panorama · dados abertos da ANAC", "Panorama", "dos atrasos", "ANAC", lead)
        st.error("Arquivo models/metricas.json não encontrado.")
        return

    metricas = load_metricas()
    treino = metricas["periodo_treino"]
    teste = metricas["periodo_teste"]
    taxa_geral = treino["taxa_atraso"]
    inicio = date.fromisoformat(treino["inicio"])
    fim = date.fromisoformat(teste["fim"])
    meses = (fim.year - inicio.year) * 12 + fim.month - inicio.month + 1

    abertura(
        "Panorama · dados abertos da ANAC",
        f"1 em cada {round(1 / taxa_geral)} voos",
        "sai atrasado",
        "ANAC",
        lead,
    )

    st.html(
        '<div class="pv-grid c4">'
        + numero(
            meses,
            f"meses · {formatar_mes_ano(treino['inicio'])} a {formatar_mes_ano(teste['fim'])}"
        )
        + numero(
            formatar_inteiro(treino["voos"] + teste["voos"]),
            "voos com desfecho conhecido",
            destaque="blue"
        )
        + numero(len(metricas["companhias"]), "companhias")
        + numero(len(metricas["destinos"]), "destinos")
        + "</div>"
    )

    if not FIGURES_PATH.exists():
        st.error("A pasta figures/ não foi encontrada.")
        return

    secao("Distribuição dos atrasos", "A maioria sai", "no horário")

    col_figura, col_cartoes = st.columns([1.7, 1], gap="medium")

    with col_figura:
        mostrar_figura(
            "02_distribuicao_atraso_minutos.png",
            "Distribuição do tempo de atraso",
            f"{formatar_percentual(1 - taxa_geral)} dos voos do treino saem com até "
            "15 min de atraso; a cauda é longa e chega a mais de mil minutos."
        )

    with col_cartoes:
        st.html(
            '<div class="pv-grid">'
            + numero(
                formatar_percentual(taxa_geral),
                "dos voos do treino atrasaram mais de 15 min",
                destaque="blue"
            )
            + cartao(
                "Alvo",
                "atrasou = 1 quando a partida real passa da prevista em mais de 15 min"
            )
            + cartao(
                "Quando prever",
                "Antes do voo, só com o que se sabe na hora da compra",
                estilo="dark"
            )
            + "</div>"
        )

    secao("O que a exploração mostrou", "Destino e horário", "pesam")

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        mostrar_figura(
            "02_taxa_atraso_por_destino.png",
            "Taxa de atraso por destino",
            "Lisboa (24,7%), Campinas (19,5%) e Guarulhos (19,3%) atrasam mais; "
            "Congonhas, só 5,9%."
        )

    with col2:
        mostrar_figura(
            "02_taxa_atraso_por_hora.png",
            "Taxa de atraso por hora prevista",
            "Fim da tarde e noite atrasam mais: 22,2% às 16h e 39,6% às 23h."
        )

    secao("Calendário e companhias", "O resto", "varia pouco")

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        mostrar_figura(
            "02_taxa_atraso_por_dia_semana.png",
            "Taxa de atraso por dia da semana",
            "Varia pouco entre os dias: de 10,4% a 16,2%."
        )

    with col2:
        mostrar_figura(
            "02_taxa_atraso_por_mes.png",
            "Taxa de atraso por mês",
            "De 11,3% (julho) a 16,7% (dezembro); abril (16,3%) é o outro pico."
        )

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        mostrar_figura(
            "02_taxa_atraso_por_companhia.png",
            "Taxa de atraso por companhia aérea",
            "O efeito da companhia vem em boa parte do destino: 48% dos voos da "
            "TAM vão para Guarulhos e 67% dos da TAP, para Lisboa."
        )

    rodape(
        f"Só no treino · {formatar_mes_ano(treino['inicio'])} a "
        f"{formatar_mes_ano(treino['fim'])} · notebook 02",
        "Dados abertos da ANAC · VRA"
    )


# Página "Sobre o modelo"

def pagina_modelo():
    if not METRICAS_PATH.exists():
        abertura("Sobre o modelo", "Sobre", "o modelo", "Teste")
        st.error("Arquivo models/metricas.json não encontrado.")
        return

    metricas = load_metricas()
    teste = metricas["teste"]
    baseline = teste["baseline"]
    modelo = teste["modelo"]
    treino = metricas["periodo_treino"]
    periodo_teste = metricas["periodo_teste"]

    (vn, fp), (fn, vp) = modelo["matriz_confusao"]
    atrasos = vp + fn
    acuracia_baseline = (sum(baseline["matriz_confusao"][0])) / periodo_teste["voos"]
    periodo = (
        f"{formatar_mes_ano(periodo_teste['inicio'])} a "
        f"{formatar_mes_ano(periodo_teste['fim'])}"
    )

    abertura(
        f"Resultado no teste · {periodo}",
        f"{formatar_inteiro(vp)} de {formatar_inteiro(atrasos)}",
        "atrasos detectados",
        "Teste",
        lead=(
            f"{escape(metricas['modelo'])}, limiar {formatar_score(metricas['limiar'])}. "
            "Treinado no passado e avaliado uma única vez no futuro."
        ),
    )

    st.html(
        '<div class="pv-linha">'
        '<div class="pv-seg treino">'
        f'<p class="t">Treino · {formatar_mes_ano(treino["inicio"])} a '
        f'{formatar_mes_ano(treino["fim"])}</p>'
        f'<p>{formatar_inteiro(treino["voos"])} voos · '
        f'{formatar_data(treino["inicio"])} até {formatar_data(treino["fim"])} · '
        "exploração, escolha do modelo, validação e limiar</p>"
        "</div>"
        '<div class="pv-seg teste">'
        '<p class="t">Teste</p>'
        f'<p>{formatar_data(periodo_teste["inicio"])} até '
        f'{formatar_data(periodo_teste["fim"])}<br>'
        f'{formatar_inteiro(periodo_teste["voos"])} voos</p>'
        "</div>"
        "</div>"
    )

    secao("Desempenho no conjunto de teste", "Modelo", "× baseline")

    st.html(
        '<div class="pv-grid c4">'
        + numero(
            formatar_decimal(modelo["pr_auc"]),
            f"PR-AUC · baseline fica em {formatar_decimal(baseline['pr_auc'])}",
            estilo="dark"
        )
        + numero(
            f"{modelo['recall'] * 100:.0f}%",
            "Recall · atrasos que o modelo pega"
        )
        + numero(
            f"{modelo['precisao'] * 100:.0f}%",
            "Precisão · alertas que viram atraso"
        )
        + numero(
            formatar_decimal(modelo["f1"]),
            f"F1 · baseline fica em {formatar_decimal(baseline['f1'])}"
        )
        + "</div>"
        '<p class="pv-small" style="margin-top:16px"><b>Por que não acurácia?</b> '
        "O baseline, que sempre prevê a classe mais frequente (“nunca atrasa”), "
        f"acerta {acuracia_baseline * 100:.0f}% sem pegar nenhum atraso; por isso F1, "
        f"recall e PR-AUC. Custo do modelo: {formatar_inteiro(fp)} alarmes falsos.</p>"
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

    with st.expander("Tabela completa: baseline × modelo"):
        st.dataframe(
            tabela.style.format(formatar_decimal),
            width="stretch"
        )
        st.caption(
            "Valores calculados no conjunto de teste e carregados "
            "diretamente de models/metricas.json."
        )

    secao("Matriz de confusão", "Onde acerta", "e onde erra")

    col_tabela, col_figura = st.columns([1, 1.2], gap="medium")

    with col_tabela:
        st.html(
            '<div class="pv-grid c2">'
            + numero(formatar_inteiro(vp), "atrasos detectados", destaque="blue")
            + numero(formatar_inteiro(fn), "atrasos que passaram", estilo="warn")
            + numero(formatar_inteiro(fp), "alarmes falsos")
            + numero(formatar_inteiro(vn), "voos no horário, sem alerta")
            + "</div>"
        )

    with col_figura:
        mostrar_figura(
            "03_matriz_confusao.png",
            "Matriz de confusão do modelo",
            "A diagonal principal representa as classificações corretas. "
            "Os demais valores representam erros de classificação."
        )

    secao("Onde o modelo erra", "Aprende rotas,", "não voos")

    col_figura, col_cartoes = st.columns([1.7, 1], gap="medium")

    with col_figura:
        mostrar_figura(
            "03_importancia_variaveis.png",
            "Importância das variáveis (permutação)",
            "Queda no PR-AUC do teste quando os valores de cada variável são "
            "embaralhados. Companhia, dia da semana e feriado ficam abaixo da "
            "variação entre repetições."
        )

    with col_cartoes:
        st.html(
            '<div class="pv-grid">'
            + numero("0,092", "queda no PR-AUC sem o destino", destaque="blue")
            + numero("0,064", "queda no PR-AUC sem a hora prevista")
            + cartao(
                "Leitura",
                "O modelo aprende o histórico de cada rota e horário, não a causa "
                "de um atraso específico.",
                estilo="dark"
            )
            + "</div>"
        )

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        mostrar_figura(
            "03_erros_por_destino.png",
            "Erros por destino",
            "Para Congonhas, Salvador e Confins o modelo nunca marca atraso; "
            "para Guarulhos e Campinas, marca a maioria dos voos."
        )

    with col2:
        mostrar_figura(
            "03_erros_por_faixa_horaria.png",
            "Erros por faixa horária",
            "De madrugada e de manhã quase não detecta atraso (falso negativo de "
            "89% e 87%), mas são faixas com poucos atrasos."
        )

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        mostrar_figura(
            "03_erros_por_mes.png",
            "Erros por mês",
            "Erro estável de agosto a outubro: deixa passar de 42% a 51% dos "
            "atrasos por mês."
        )

    with col2:
        mostrar_figura(
            "03_erros_por_companhia.png",
            "Erros por companhia",
            "Companhias com poucos voos no teste, como a JES, com só 4 atrasos, "
            "não dão base para conclusão."
        )

    secao("Limitações", "O que o modelo", "não vê")

    st.html(
        '<div class="pv-grid c3">'
        + cartao(
            "Causas de fora",
            "Sem clima, tráfego aéreo nem atraso do voo anterior da aeronave"
        )
        + cartao(
            "Recorte",
            "Só voos regulares e só partidas de Natal: não vale para outros aeroportos"
        )
        + cartao("Malha muda", "Rotas novas ou raras têm poucos exemplos no treino")
        + cartao(
            "Teste curto",
            "3 meses: dezembro e abril, os meses de pico, ficaram fora"
        )
        + cartao(
            "Pontuação",
            "Não é probabilidade: o app mostra a taxa real de atraso da faixa"
        )
        + cartao(
            "Consequência",
            f"Mesma rota e horário, mesma pontuação: {(1 - modelo['recall']) * 100:.0f}% "
            "dos atrasos passam",
            estilo="dark"
        )
        + "</div>"
    )

    with st.expander("Ler o documento completo de limitações"):
        if LIMITACOES_PATH.exists():
            limitacoes = LIMITACOES_PATH.read_text(encoding="utf-8")

            # O título do documento repetiria o da seção.
            if limitacoes.startswith("# "):
                limitacoes = limitacoes.split("\n", 1)[1]

            st.markdown(limitacoes)

        else:
            st.warning(
                "O arquivo docs/limitacoes.md ainda não foi encontrado. "
                "Adicione o documento para apresentar as limitações "
                "do modelo nesta página."
            )

    rodape(
        f"Teste usado uma única vez · limiar {formatar_score(metricas['limiar'])} · "
        f"{formatar_inteiro(periodo_teste['voos'])} voos, "
        f"{formatar_percentual(periodo_teste['taxa_atraso'])} atrasados",
        "Notebook 03"
    )


# navegação do app

st.html(ESTILO)

paginas = [
    st.Page(pagina_previsao, title="Vai atrasar?", default=True),
    st.Page(pagina_panorama, title="Panorama", url_path="panorama"),
    st.Page(pagina_modelo, title="Sobre o modelo", url_path="modelo"),
]

pagina_atual = st.navigation(paginas, position="hidden")

cabecalho(paginas, pagina_atual)

pagina_atual.run()
