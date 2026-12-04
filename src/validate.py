"""Confere se os CSVs mensais do VRA têm as colunas obrigatórias do projeto."""

from pathlib import Path

COLUNAS_OBRIGATORIAS = [
    "ICAO Empresa Aérea",
    "ICAO Aeródromo Origem",
    "ICAO Aeródromo Destino",
    "Partida Prevista",
    "Partida Real",
    "Situação Voo",
    "Código Tipo Linha",
]


def ler_cabecalho(caminho: Path) -> list[str]:
    with open(caminho, "r", encoding="utf-8-sig") as f:
        f.readline()  # linha de metadado ("Atualizado em: ...")
        cabecalho = f.readline().strip()
    return [c.strip('"') for c in cabecalho.split(";")]


def colunas_faltando(caminho: Path, colunas_obrigatorias: list[str] = COLUNAS_OBRIGATORIAS) -> list[str]:
    colunas = ler_cabecalho(caminho)
    return [c for c in colunas_obrigatorias if c not in colunas]


def validar_colunas(arquivos: list[Path], colunas_obrigatorias: list[str] = COLUNAS_OBRIGATORIAS) -> None:
    problemas = {
        arquivo.name: faltando
        for arquivo in arquivos
        if (faltando := colunas_faltando(arquivo, colunas_obrigatorias))
    }

    if problemas:
        detalhes = "\n".join(f"  {nome}: faltam {faltando}" for nome, faltando in problemas.items())
        raise ValueError(
            f"Há meses sem as colunas obrigatórias — ver lista abaixo antes de prosseguir.\n{detalhes}"
        )

    print(f"Todos os {len(arquivos)} meses têm as colunas obrigatórias.")
