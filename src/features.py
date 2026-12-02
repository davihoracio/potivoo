import pandas as pd
import holidays

def criar_features(df): # Função de engenharia de atributos para a etapa de modelagem
    """
    Cria variáveis temporais e de calendário a partir da coluna
    'partida_prevista'.

    Colunas criadas:
        - hora: hora prevista de partida (0 a 23).
        - dia_semana: dia da semana (0 = segunda-feira, 6 = domingo).
        - mes: mês da partida (1 a 12).
        - feriado: indica se a data é feriado nacional ou estadual no RN (0 ou 1).
        - vespera_feriado: indica se o dia seguinte é feriado (0 ou 1).

    A função utiliza apenas informações conhecidas antes do voo,
    evitando vazamento de dados (data leakage).

    Args:
        df (pd.DataFrame): DataFrame contendo a coluna 'partida_prevista'.

    Returns:
        pd.DataFrame: cópia do DataFrame original com as novas features.
    """

    # Cria uma cópia para trabalhar
    df = df.copy()

    # Converte a coluna para datetime
    df["partida_prevista"] = pd.to_datetime(
        df["partida_prevista"],
        errors="coerce"
    )
    # Extrai informações temporais
    df["hora"] = df["partida_prevista"].dt.hour
    df["dia_semana"] = df["partida_prevista"].dt.dayofweek
    df["mes"] = df["partida_prevista"].dt.month

    # feriados nacionais e estaduais do Rio Grande do Norte.
    feriados = holidays.Brazil(subdiv="RN")

    # Extrai as datas desconsiderando o horário.
    datas = df["partida_prevista"].dt.date

    # Identifica feriados.
    df["feriado"] = datas.map(
        lambda data: int(data in feriados) if pd.notna(data) else 0
    )

    # Identifica vésperas de feriado.
    df["vespera_feriado"] = datas.map(
        lambda data: int(
            data is not pd.NaT and
            (data + pd.Timedelta(days=1)) in feriados
        ) if pd.notna(data) else 0
    )

    return df