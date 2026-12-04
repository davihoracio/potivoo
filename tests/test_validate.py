from pathlib import Path

import pytest

from src.validate import COLUNAS_OBRIGATORIAS, colunas_faltando, validar_colunas


def escrever_csv(caminho: Path, colunas: list[str]) -> None:
    cabecalho = ";".join(f'"{c}"' for c in colunas)
    caminho.write_text(
        f"Atualizado em: 2026-11-28\n{cabecalho}\n",
        encoding="utf-8-sig",
    )


def test_colunas_faltando_retorna_vazio_quando_arquivo_tem_todas_obrigatorias(tmp_path):
    arquivo = tmp_path / "VRA_202510.csv"
    escrever_csv(arquivo, COLUNAS_OBRIGATORIAS + ["Chegada Prevista"])

    assert colunas_faltando(arquivo) == []


def test_colunas_faltando_retorna_as_colunas_ausentes(tmp_path):
    arquivo = tmp_path / "VRA_202510.csv"
    colunas_sem_partida_real = [c for c in COLUNAS_OBRIGATORIAS if c != "Partida Real"]
    escrever_csv(arquivo, colunas_sem_partida_real)

    assert colunas_faltando(arquivo) == ["Partida Real"]


def test_validar_colunas_nao_levanta_erro_quando_todos_arquivos_completos(tmp_path):
    arquivo1 = tmp_path / "VRA_202509.csv"
    arquivo2 = tmp_path / "VRA_202510.csv"
    escrever_csv(arquivo1, COLUNAS_OBRIGATORIAS)
    escrever_csv(arquivo2, COLUNAS_OBRIGATORIAS)

    validar_colunas([arquivo1, arquivo2])


def test_validar_colunas_levanta_erro_citando_arquivo_e_colunas_faltando(tmp_path):
    arquivo_ok = tmp_path / "VRA_202509.csv"
    arquivo_quebrado = tmp_path / "VRA_202510.csv"
    escrever_csv(arquivo_ok, COLUNAS_OBRIGATORIAS)
    escrever_csv(arquivo_quebrado, [c for c in COLUNAS_OBRIGATORIAS if c != "Situação Voo"])

    with pytest.raises(ValueError) as excinfo:
        validar_colunas([arquivo_ok, arquivo_quebrado])

    assert "VRA_202510.csv" in str(excinfo.value)
    assert "Situação Voo" in str(excinfo.value)
