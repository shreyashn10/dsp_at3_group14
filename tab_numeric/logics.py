"""Numeric Series tab: data-processing logic (no Streamlit code here).

Planned contents:
    - get_numeric_columns(df)
    - compute_numeric_stats(series)
    - get_top_frequent_values(series, n=20)
    - prepare_histogram_data(series)
"""

from typing import Dict, List, Optional, Union

import pandas as pd


def get_numeric_columns(df: pd.DataFrame) -> List[str]:
    """Return the names of the numeric columns in a DataFrame.

    Numeric means an integer or float dtype (including Pandas' nullable
    Int64/Float64). Booleans, datetimes, categories and text columns that
    merely look like numbers are not included.

    Args:
        df: The uploaded dataset.

    Returns:
        Column names in their original order. An empty list is returned when
        there is no data or no numeric column.
    """
    if df is None or df.empty:
        return []

    numeric_df = df.select_dtypes(include="number", exclude="timedelta")
    return list(numeric_df.columns)


def _to_float_or_none(value) -> Optional[float]:
    """Convert a Pandas result to a plain float, or None if it is undefined.

    Statistics such as the mean of an all-missing column come back from
    Pandas as NaN (or pd.NA). Returning None lets the display layer show a
    clear "not available" text instead of "nan".
    """
    if pd.isna(value):
        return None
    return float(value)


def compute_numeric_stats(series: pd.Series) -> Dict[str, Union[int, float, None]]:
    """Calculate the nine summary statistics for one numeric column.

    Missing values (NaN) are ignored by the mean, standard deviation,
    minimum, maximum, median and unique count, and are reported separately.
    Infinite values are not treated as missing.

    Args:
        series: A numeric column, for example ``df["age"]``.

    Returns:
        A dictionary in the order the assignment lists them:
        unique_values, missing_values, zero_values, negative_values,
        mean, std, min, max, median. The four counts are integers. The
        other five are floats, or None when they cannot be calculated
        (an all-missing column, or a standard deviation from one value).
    """
    return {
        "unique_values": int(series.nunique()),
        "missing_values": int(series.isna().sum()),
        "zero_values": int((series == 0).sum()),
        "negative_values": int((series < 0).sum()),
        "mean": _to_float_or_none(series.mean()),
        "std": _to_float_or_none(series.std()),
        "min": _to_float_or_none(series.min()),
        "max": _to_float_or_none(series.max()),
        "median": _to_float_or_none(series.median()),
    }


def get_top_frequent_values(series: pd.Series, n: int = 20) -> pd.DataFrame:
    """Return the n most frequent values of a numeric column.

    Missing values are not counted as a value. The percentage of each value
    is its share of all non-missing values, as a percentage between 0 and 100
    (for example 25 means 25%). It is calculated before the table is cut
    to n rows, so the percentages always relate to the whole column.

    Rows are sorted by occurrence (highest first). Values with the same
    occurrence are sorted from smallest to largest, so the order is the same
    every time.

    Args:
        series: A numeric column, for example ``df["age"]``.
        n: How many values to return (the assignment asks for 20).

    Returns:
        A DataFrame with the columns ``value``, ``occurrence`` and
        ``percentage``. It has no rows if the column has no values.
    """
    counts = series.value_counts(dropna=True)
    total = counts.sum()

    table = counts.rename_axis("value").reset_index(name="occurrence")
    table["percentage"] = table["occurrence"] / total * 100 if total > 0 else 0.0

    table = table.sort_values(["occurrence", "value"], ascending=[False, True])
    return table.head(n).reset_index(drop=True)


def prepare_histogram_data(series: pd.Series) -> pd.DataFrame:
    """Return the values of a numeric column in a form ready for a histogram.

    Missing values and infinite values cannot be placed in a bin, so they are
    removed. The binning itself is done by Altair in display.py.

    Args:
        series: A numeric column, for example ``df["age"]``.

    Returns:
        A DataFrame with one float column called ``value``. It has no rows
        if the column has nothing to plot. The original series is unchanged.
    """
    values = series.dropna().astype(float)
    values = values[values.abs() != float("inf")]
    return pd.DataFrame({"value": values.reset_index(drop=True)})
