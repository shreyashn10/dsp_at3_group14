import pandas as pd

def get_dataframe_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return row, column, duplicate-row and missing-row counts."""
    return pd.DataFrame({
        "Description": [
            "Number of Rows",
            "Number of Columns",
            "Number of Duplicated Rows",
            "Number of Rows with Missing Values",
        ],
        "Value": [
            int(df.shape[0]),
            int(df.shape[1]),
            int(df.duplicated().sum()),
            int(df.isna().any(axis=1).sum()),
        ],
    })

def classify_column_dtype(series: pd.Series) -> str:
    """Classify columns as date, numeric or text."""
    if pd.api.types.is_datetime64_any_dtype(series.dtype):
        return "date"
    if pd.api.types.is_numeric_dtype(series.dtype) and not pd.api.types.is_bool_dtype(series.dtype):
        return "numeric"
    return "text"

def get_columns_information(df: pd.DataFrame) -> pd.DataFrame:
    """Return column names, data types and memory usage."""

    rows = []

    for i, name in enumerate(df.columns):
        series = df.iloc[:, i]

        rows.append({
            "column": str(name),
            "data_type": classify_column_dtype(series),
            "pandas_dtype": str(series.dtype),
            "memory": int(series.memory_usage(index=False, deep=True)),})

    return pd.DataFrame(
        rows,
        columns=["column", "data_type", "pandas_dtype", "memory"])

def get_rows_preview(
    df: pd.DataFrame,
    number_of_rows: int = 5,
    method: str = "Head",
    random_state: int = 42,
) -> pd.DataFrame:
    """Return the first, last or random sample of the requested number of rows."""
    if method not in {"Head", "Tail", "Sample"}:
        raise ValueError("method must be 'Head', 'Tail' or 'Sample'.")
    if df.empty:
        return df.copy()
    count = min(max(int(number_of_rows), 5), 50, len(df))
    if method == "Head":
        return df.head(count)
    if method == "Tail":
        return df.tail(count)
    return df.sample(n=count, random_state=random_state)