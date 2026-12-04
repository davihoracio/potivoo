# Estilo unificado de gráficos do projeto
# Objetivo: figuras com título, rótulos e unidades, legíveis(pensando na apresentação e no projetor).

"""
Uso nos notebooks (ex: notebook 02):

    from src.plot_style import aplicar_estilo, salvar_figura, PALETA

    aplicar_estilo()

    fig, ax = plt.subplots()
    ax.plot(df["ano"], df["valor"])
    ax.set_title("Evolução da taxa X por ano")
    ax.set_xlabel("Ano")
    ax.set_ylabel("Taxa X (%)")
    salvar_figura(fig, "02_evolucao_taxa_x")
"""

from __future__ import annotations
import re
import warnings
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from cycler import cycler

# Configs

# Raiz do projeto = pasta acima de src/
RAIZ_PROJETO = Path(__file__).resolve().parent.parent
PASTA_FIGURAS = RAIZ_PROJETO / "figures"
DPI_MINIMO = 150
DPI_PADRAO = 200

# Paleta 
PALETA = [
    "#0072B2",  
    "#D55E00",  
    "#009E73",  
    "#E69F00",  
    "#CC79A7",  
    "#56B4E9",  
    "#F0E442",  
    "#000000",  ]


# Estilo
def aplicar_estilo() -> None:
    #Aplica o estilo padrão .
    # chamada uma vez no início de cada notebook.
    
    mpl.rcParams.update(
        {
            # (proporção 16:9)
            "figure.figsize": (11, 6.2),
            "figure.dpi": 100,
            "savefig.dpi": DPI_PADRAO,
            "savefig.bbox": "tight",
            "savefig.facecolor": "white",
            "font.size": 16,
            "axes.titlesize": 20,
            "axes.titleweight": "bold",
            "axes.labelsize": 17,
            "xtick.labelsize": 14,
            "ytick.labelsize": 14,
            "legend.fontsize": 14,
            "legend.frameon": False,
            "lines.linewidth": 2.8,
            "lines.markersize": 8,
            "axes.prop_cycle": cycler(color=PALETA),
            "axes.grid": True,
            "grid.color": "#CCCCCC",
            "grid.alpha": 0.6,
            "grid.linewidth": 0.8,
            "axes.axisbelow": True,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


# (critério: todo gráfico salvo tem título e eixos com unidade)


# Considera "tem unidade" se o rótulo contém algo entre parênteses/colchetes,
# ex: "Temperatura (°C)", "Renda [R$]". Rótulos categóricos podem ficar sem unidade; nesse caso, só é emitido um aviso.
_PADRAO_UNIDADE = re.compile(r"[\(\[][^\)\]]+[\)\]]")


def _verificar_figura(fig: plt.Figure, nome: str) -> None:
    #Confere título e rótulos dos eixos; levanta erro se faltar título/rótulo e avisa se o rótulo não parecer ter unidade.
    eixos = [ax for ax in fig.get_axes() if ax.has_data() or ax.get_label() != "<colorbar>"]
    titulo_figura = fig._suptitle.get_text() if fig._suptitle is not None else ""

    problemas: list[str] = []
    avisos: list[str] = []

    for i, ax in enumerate(eixos):
        if not (ax.get_title() or titulo_figura):
            problemas.append(f"eixo {i}: sem título")
        if not ax.get_xlabel():
            problemas.append(f"eixo {i}: sem rótulo no eixo x")
        elif not _PADRAO_UNIDADE.search(ax.get_xlabel()):
            avisos.append(f"eixo {i}: rótulo x '{ax.get_xlabel()}' sem unidade entre parênteses")
        if not ax.get_ylabel():
            problemas.append(f"eixo {i}: sem rótulo no eixo y")
        elif not _PADRAO_UNIDADE.search(ax.get_ylabel()):
            avisos.append(f"eixo {i}: rótulo y '{ax.get_ylabel()}' sem unidade entre parênteses")

    if problemas:
        raise ValueError(
            f"Figura '{nome}' fora do padrão: " + "; ".join(problemas)
            + ". Use ax.set_title(), ax.set_xlabel() e ax.set_ylabel()."
        )
    for aviso in avisos:
        warnings.warn(
            f"Figura '{nome}': {aviso}. Se for categórico, ignore; "
            "se for numérico, inclua a unidade, ex.: 'Renda (R$)'.",
            stacklevel=3,
        )


# Salvar

def salvar_figura(fig: plt.Figure,nome: str,dpi: int = DPI_PADRAO,verificar: bool = True,) -> Path:
    #Salva a figura em `figures/<nome>.png` com dpi >= 150.

    if dpi < DPI_MINIMO:
        raise ValueError(f"dpi deve ser >= {DPI_MINIMO} (recebido: {dpi}).")

    nome = Path(nome).stem  # tolera "grafico.png"
    if verificar:
        _verificar_figura(fig, nome)

    PASTA_FIGURAS.mkdir(parents=True, exist_ok=True)
    caminho = PASTA_FIGURAS / f"{nome}.png"
    fig.savefig(caminho, dpi=dpi, bbox_inches="tight", facecolor="white")
    print(f"Figura salva em: {caminho.relative_to(RAIZ_PROJETO)}")
    return caminho
