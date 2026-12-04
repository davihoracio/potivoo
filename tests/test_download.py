import sys

import pytest

from src import download
from src.validate import COLUNAS_OBRIGATORIAS


def test_file_name_faz_zero_pad_de_mes_com_um_digito():
    assert download.file_name(2025, 1) == "VRA_202501.csv"


def test_file_name_nao_faz_zero_pad_de_mes_com_dois_digitos():
    assert download.file_name(2025, 11) == "VRA_202511.csv"


def test_months_comeca_no_primeiro_mes_e_termina_no_ultimo():
    meses = download.months()

    assert meses[0] == download.FIRST_MONTH
    assert meses[-1] == download.LAST_MONTH


def test_months_vira_o_ano_corretamente_de_dezembro_para_janeiro():
    meses = download.months()

    assert (2024, 12) in meses
    indice = meses.index((2024, 12))
    assert meses[indice + 1] == (2025, 1)


def test_anac_url_usa_mes_com_zero_pad_tanto_na_pasta_quanto_no_arquivo():
    url = download.anac_url(2025, 1)

    assert "01%20-%20Janeiro" in url
    assert "VRA_202501.csv" in url


def test_main_sai_com_codigo_1_quando_arquivo_baixado_nao_tem_colunas_obrigatorias(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(download, "RAW_DIR", tmp_path)
    monkeypatch.setattr(download, "months", lambda: [(2025, 1)])
    monkeypatch.setattr(download, "download_release", lambda: None)
    monkeypatch.setattr(sys, "argv", ["download"])

    arquivo = tmp_path / download.file_name(2025, 1)
    arquivo.write_text(
        'Atualizado em: 2026-11-28\n"Situação Voo"\n', encoding="utf-8-sig"
    )

    with pytest.raises(SystemExit) as excinfo:
        download.main()

    assert excinfo.value.code == 1


def test_main_segue_para_verificar_checksums_quando_colunas_completas(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(download, "RAW_DIR", tmp_path)
    monkeypatch.setattr(download, "months", lambda: [(2025, 1)])
    monkeypatch.setattr(download, "download_release", lambda: None)
    monkeypatch.setattr(sys, "argv", ["download"])

    arquivo = tmp_path / download.file_name(2025, 1)
    cabecalho = ";".join(f'"{c}"' for c in COLUNAS_OBRIGATORIAS)
    arquivo.write_text(f"Atualizado em: 2026-11-28\n{cabecalho}\n", encoding="utf-8-sig")

    chamou_verify = []
    monkeypatch.setattr(
        download, "verify_checksums", lambda: chamou_verify.append(True) or True
    )

    download.main()

    assert chamou_verify == [True]
