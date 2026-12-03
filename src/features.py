from datetime import timedelta
import pandas as pd
import holidays

feriados_opcionais_relevantes = ("Carnaval", "Corpus Christi")


def _montar_calendario_feriados(anos):
    """
    Monta o calendário de feriados nacionais e estaduais do RN, incluindo
    Carnaval e Corpus Christi (tratados como pontos facultativos pela
    biblioteca `holidays`, mas que impactam fortemente a demanda de voos).
    """
    feriados = holidays.Brazil(subdiv="RN", years=anos)
    opcionais = holidays.Brazil(
        subdiv="RN",
        years=anos,
        categories=("optional",),
    )

    feriados.update(
        {
            data: nome
            for data, nome in opcionais.items()
            if any(chave in nome for chave in feriados_opcionais_relevantes)
        }
    )
    return feriados


def criar_features(df):  # Função de engenharia de atributos para a etapa de modelagem
    """
    Cria variáveis temporais e de calendário a partir da coluna
    'partida_prevista'.

    Colunas criadas:
        - hora: hora prevista de partida (0 a 23).
        - dia_semana: dia da semana (0 = segunda-feira, 6 = domingo).
        - mes: mês da partida (1 a 12).
        - feriado: indica se a data é feriado nacional ou estadual no RN,
          incluindo Carnaval e Corpus Christi (0 ou 1).
        - vespera_feriado: indica se o dia seguinte é feriado (0 ou 1).

    A função utiliza apenas informações conhecidas antes do voo,
    evitando vazamento de dados (data leakage).

    Args:
        df (pd.DataFrame): DataFrame contendo a coluna 'partida_prevista'.

    Returns:
        pd.DataFrame: cópia do DataFrame original com as novas features.
    """

    df = df.copy()

    # conversao
    df["partida_prevista"] = pd.to_datetime(
        df["partida_prevista"],
        errors="coerce"
    )


    df["hora"] = df["partida_prevista"].dt.hour
    df["dia_semana"] = df["partida_prevista"].dt.dayofweek
    df["mes"] = df["partida_prevista"].dt.month

    # Anos presentes nos dados (+1 para cobrir a véspera de 31/12).
    anos_dados = df["partida_prevista"].dt.year.dropna().astype(int)
    if anos_dados.empty:
        df["feriado"] = 0
        df["vespera_feriado"] = 0
        return df

    anos = range(anos_dados.min(), anos_dados.max() + 2)
    feriados = _montar_calendario_feriados(anos)

    
    datas = df["partida_prevista"].dt.date
    # desconsiderando o horário
    
    df["feriado"] = datas.map(# feriados
        lambda data: int(data in feriados) if pd.notna(data) else 0
    )

    df["vespera_feriado"] = datas.map(# vésperas de feriado
        lambda data: int((data + timedelta(days=1)) in feriados)
        if pd.notna(data) else 0
    )

    return df