"""Numeric Series tab: data-processing logic (no Streamlit code here).

Planned contents:
    - get_numeric_columns(df)
    - compute_numeric_stats(series)
    - get_top_frequent_values(series, n=20)
    - prepare_histogram_data(series)
"""

from typing import List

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
