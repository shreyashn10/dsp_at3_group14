import pandas as pd


def get_text_columns(df: pd.DataFrame) -> list[str]:
    """Return columns containing text (object or pandas string dtype)."""
    return [name for name in df.columns if pd.api.types.is_object_dtype(df[name]) or isinstance(df[name].dtype, pd.StringDtype)]


def text_statistics(series: pd.Series) -> pd.DataFrame:
    """Compute required text-series statistics, excluding missing values from string tests."""
    valid = series.dropna().astype(str)
    mode = series.mode(dropna=True)
    stats = {
        "Number of unique values": series.nunique(dropna=True),
        "Number of missing values": series.isna().sum(),
        "Number of rows with empty strings": valid.eq("").sum(),
        "Number of rows with only whitespaces": valid.map(lambda value: bool(value) and value.isspace()).astype(bool).sum(),
        "Number of rows with only lowercase characters": valid.map(lambda value: value.islower()).astype(bool).sum(),
        "Number of rows with only uppercase characters": valid.map(lambda value: value.isupper()).astype(bool).sum(),
        "Number of rows with only alphabetic characters": valid.map(lambda value: value.isalpha()).astype(bool).sum(),
        "Number of rows with only numeric characters": valid.map(lambda value: value.isnumeric()).astype(bool).sum(),
        "Mode value": mode.iloc[0] if not mode.empty else "N/A",
    }
    # Store every value as text: counts and the mode would otherwise mix types in
    # one column, which Streamlit cannot convert to Arrow without a warning.
    return pd.DataFrame({
        "Statistic": list(stats.keys()),
        "Value": [str(value) for value in stats.values()],
    })


def value_frequencies(series: pd.Series) -> pd.DataFrame:
    """Return counts and percentages for each nonmissing text value.

    Percentage is a percentage (0 to 100) of the non-missing values. It is
    stored at full precision; the display format decides how many decimals to
    show, as in the Numeric and Datetime tabs.
    """
    counts = series.dropna().astype(str).value_counts()
    total = int(counts.sum())
    return pd.DataFrame({
        "Value": counts.index.astype(str),
        "Occurrences": counts.to_numpy(),
        "Percentage": counts.to_numpy() / total * 100 if total else [],
    }).reset_index(drop=True)
