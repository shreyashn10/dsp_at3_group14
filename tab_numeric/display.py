"""Numeric Series tab: Streamlit user interface.

Calls the functions in logics.py and decides how results are displayed.
The main app only needs to call render_numeric_tab(df).
"""

from typing import Dict, Optional, Union

import altair as alt
import pandas as pd
import streamlit as st

from tab_numeric.logics import (
    compute_numeric_stats,
    get_numeric_columns,
    get_top_frequent_values,
    prepare_histogram_data,
)

SELECT_LABEL = "Which numeric column do you want to explore"
SELECT_KEY = "numeric_column_select"  # unique key: every tab has its own selectbox
MAX_BINS = 25  # upper limit of histogram bars, similar to the assignment screenshot

# Row labels of the statistics table, in the order the assignment lists them.
STAT_LABELS = {
    "unique_values": "Number of Unique Values",
    "missing_values": "Number of Rows with Missing Values",
    "zero_values": "Number of Rows with 0",
    "negative_values": "Number of Rows with Negative Values",
    "mean": "Average Value",
    "std": "Standard Deviation Value",
    "min": "Minimum Value",
    "max": "Maximum Value",
    "median": "Median Value",
}
COUNT_KEYS = ("unique_values", "missing_values", "zero_values", "negative_values")


def _format_stat(key: str, value: Union[int, float, None]) -> str:
    """Turn one statistic into display text.

    Counts are shown as whole numbers. Other values keep up to four decimals
    (trailing zeros removed, but at least one decimal kept). Very large or
    very small values switch to scientific notation. None becomes "N/A".
    """
    if value is None:
        return "N/A"
    if key in COUNT_KEYS:
        return str(value)
    if abs(value) >= 1e15 or (value != 0 and abs(value) < 1e-4):
        return f"{value:.4e}"
    text = f"{value:.4f}".rstrip("0")
    return text + "0" if text.endswith(".") else text


def _build_stats_table(stats: Dict[str, Union[int, float, None]]) -> pd.DataFrame:
    """Build the two-column (Description, Value) table shown on screen."""
    return pd.DataFrame(
        {
            "Description": list(STAT_LABELS.values()),
            "Value": [_format_stat(key, stats[key]) for key in STAT_LABELS],
        }
    )


def render_numeric_tab(df: Optional[pd.DataFrame]) -> None:
    """Draw the Numeric Series tab for the uploaded dataset.

    Args:
        df: The DataFrame created from the uploaded CSV file.
    """
    if df is None or df.empty:
        st.info("There is no data to analyse. Please upload a CSV file with at least one row.")
        return

    numeric_columns = get_numeric_columns(df)
    if not numeric_columns:
        st.info("This dataset has no numeric columns.")
        return

    column = st.selectbox(SELECT_LABEL, numeric_columns, key=SELECT_KEY)

    series = df[column]
    if isinstance(series, pd.DataFrame):
        st.warning(f"The column name '{column}' appears more than once, so it cannot be analysed.")
        return

    st.subheader("Numeric Column")
    stats_table = _build_stats_table(compute_numeric_stats(series))
    # Explicit integer index: newer Streamlit hides a plain 0..n-1 index in st.table.
    st.table(stats_table.set_axis(stats_table.index.to_numpy(), axis=0))

    _render_histogram(series, column)
    _render_frequent_values(series)


def _render_histogram(series: pd.Series, column: str) -> None:
    """Show an interactive Altair histogram of the selected column."""
    st.subheader("Histogram")

    data = prepare_histogram_data(series)
    if data.empty:
        st.info("This column has no values to plot.")
        return

    x_title = f"{column} (binned)"
    bins = alt.Bin(maxbins=MAX_BINS)
    chart = (
        alt.Chart(data)
        .mark_bar()
        .encode(
            x=alt.X("value:Q", bin=bins, title=x_title),
            y=alt.Y("count()", title="Count of Records"),
            tooltip=[
                alt.Tooltip("value:Q", bin=bins, title=x_title),
                alt.Tooltip("count()", title="Count of Records"),
            ],
        )
        .interactive()
    )
    st.altair_chart(chart)


def _render_frequent_values(series: pd.Series) -> None:
    """Show the 20 most frequent values as an interactive (sortable) table."""
    st.subheader("Most Frequent Values")

    frequent = get_top_frequent_values(series, n=20)
    if frequent.empty:
        st.info("This column has no values to count.")
        return

    st.dataframe(
        frequent,
        column_config={
            "value": st.column_config.NumberColumn("value", format="%.4f"),
            "occurrence": st.column_config.NumberColumn("occurrence", format="%d"),
            "percentage": st.column_config.NumberColumn("percentage", format="%.4f"),
        },
    )
