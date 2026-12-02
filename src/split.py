import pandas as pd


def split_temporal(
    df: pd.DataFrame,
    date_column: str = "partida_prevista",
    test_months: int = 3,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Separa a base em treino e teste pelo tempo, sem embaralhar.

    Teste: últimos `test_months` meses pela partida prevista. Treino: todo o resto.
    """

    if date_column not in df.columns:
        raise KeyError(f"Coluna '{date_column}' não encontrada na base.")

    if not pd.api.types.is_datetime64_any_dtype(df[date_column]):
        raise TypeError(
            f"Coluna '{date_column}' precisa ser datetime, mas é "
            f"{df[date_column].dtype}. Converta antes com pd.to_datetime."
        )

    if df[date_column].isna().any():
        n_missing = df[date_column].isna().sum()
        raise ValueError(
            f"Coluna '{date_column}' tem {n_missing} linhas sem data (NaT). "
            "Trate essas linhas na preparação antes de dividir."
        )

    periods = df[date_column].dt.to_period("M")
    months = sorted(periods.unique())
    if len(months) <= test_months:
        raise ValueError(
            f"A base tem só {len(months)} meses, mas o teste pede {test_months}. "
            "Não sobra nenhum mês para o treino."
        )

    test_periods = months[-test_months:]

    test_mask = periods.isin(test_periods)
    train = df[~test_mask].sort_values(date_column).copy()
    test = df[test_mask].sort_values(date_column).copy()

    assert test[date_column].min() > train[date_column].max(), (
        "Vazamento temporal: há data no teste anterior ou igual "
        "à última data do treino."
    )

    _summary("Treino", train, date_column)
    _summary("Teste", test, date_column)

    return train, test


def _summary(name: str, part: pd.DataFrame, date_column: str) -> None:
    start = part[date_column].min()
    end = part[date_column].max()
    print(f"{name}: {start:%d/%m/%Y} a {end:%d/%m/%Y} — {len(part)} linhas")
