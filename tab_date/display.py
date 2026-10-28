"""
Datetime Series tab: Streamlit user interface.
"""

from typing import Dict, Optional, Union

import altair as alt
import pandas as pd
import streamlit as st

from tab_date.logics import (
    compute_datetime_stats,
    convert_to_datetime,
    count_unparseable_values,
    get_date_candidate_columns,
    get_top_frequent_values,
    has_time_component,
    prepare_histogram_data,
)

SELECT_LABEL = "Which datetime column do you want to explore"
SELECT_KEY = "datetime_column_select"  # unique key: every tab has its own selectbox
MAX_BINS = 25  # same upper limit of histogram bars as the Numeric tab
YEAR_LABEL_MIN_DAYS = 730  # spans of 2+ years label the axis by year only

# Row labels of the statistics table, in the order the assignment lists them.
STAT_LABELS = {
    "unique_values": "Number of Unique Values",
    "missing_values": "Number of Rows with Missing Values",
    "min_date": "Minimum Date",
    "max_date": "Maximum Date",
    "weekend_dates": "Number of Weekend Dates",
    "weekday_dates": "Number of Weekday Dates",
    "future_dates": "Number of Dates in the Future",
    "rows_1900": "Number of Rows with 1900-01-01",
    "rows_1970": "Number of Rows with 1970-01-01",
}
DATE_KEYS = ("min_date", "max_date")


def _format_stat(
    key: str,
    value: Union[int, pd.Timestamp, None],
    show_time: bool,
) -> str:
    """
    Turn one statistic into display text.

    Counts are shown as whole numbers. Dates are shown as YYYY-MM-DD, with
    the time added only when the column contains times. None becomes "N/A".
    """
    if value is None:
        return "N/A"
    if key in DATE_KEYS:
        # Built from the parts instead of strftime: strftime fails for years
        # below 1 and does not zero-pad years below 1000 on every system.
        text = f"{value.year:04d}-{value.month:02d}-{value.day:02d}"
        if show_time:
            text += f" {value.hour:02d}:{value.minute:02d}:{value.second:02d}"
        return text
    return str(value)


def _build_stats_table(
    stats: Dict[str, Union[int, pd.Timestamp, None]],
    show_time: bool,
) -> pd.DataFrame:
    """
    Build the two-column (Description, Value) table shown on screen.
    """
    return pd.DataFrame(
        {
            "Description": list(STAT_LABELS.values()),
            "Value": [_format_stat(key, stats[key], show_time) for key in STAT_LABELS],
        }
    )


def display_datetime_tab(df: Optional[pd.DataFrame]) -> None:
    """
    Draw the Datetime Series tab for the uploaded dataset.
    """
    if df is None or df.empty:
        st.info("There is no data to analyse. Please upload a CSV file with at least one row.")
        return

    columns, is_fallback = get_date_candidate_columns(df)
    if not columns:
        st.info("This dataset has no datetime or text columns to explore.")
        return

    if is_fallback:
        st.caption(
            "No datetime columns were detected, so the text columns are listed. "
            "The selected column will be converted to dates."
        )

    column = st.selectbox(SELECT_LABEL, columns, key=SELECT_KEY)

    original = df[column]
    if isinstance(original, pd.DataFrame):
        st.warning(f"The column name '{column}' appears more than once, so it cannot be analysed.")
        return

    series = convert_to_datetime(original)

    if series.notna().sum() == 0:
        st.warning(
            f"None of the values in '{column}' could be read as dates. "
            "Please choose another column."
        )
        return

    unparseable = count_unparseable_values(original, series)
    if unparseable:
        st.warning(
            f"{unparseable:,} value(s) in '{column}' could not be read as dates "
            "and are counted as missing."
        )

    show_time = has_time_component(series)

    st.subheader("Datetime Column")
    st.table(_build_stats_table(compute_datetime_stats(series), show_time))

    _render_histogram(series, column)
    _render_frequent_values(series, show_time)

def _axis_date_format(data: pd.DataFrame) -> str:
    """Choose the date format for the histogram's x-axis labels.

    Binned dates have no natural label format, and Altair falls back to
    times of day (":40", "10 AM"). Long spans are labelled by year; shorter
    spans need the full date, or every label would show the same year.
    """
    low, high = data["value"].min(), data["value"].max()
    try:
        # Plain datetimes: subtracting two pandas Timestamps overflows for
        # spans of more than about 292 years.
        span_days = (high.to_pydatetime(warn=False) - low.to_pydatetime(warn=False)).days
    except (ValueError, OverflowError):
        span_days = (high.year - low.year) * 365  # years outside datetime's range
    return "%Y" if span_days >= YEAR_LABEL_MIN_DAYS else "%Y-%m-%d"


def _render_histogram(series: pd.Series, column: str) -> None:
    """Show an interactive Altair histogram of the selected column."""
    st.subheader("Histogram")

    data = prepare_histogram_data(series)
    if data.empty:
        st.info("This column has no dates to plot.")
        return

    x_title = f"{column} (binned)"
    bins = alt.Bin(maxbins=MAX_BINS)
    axis = alt.Axis(format=_axis_date_format(data), formatType="time", labelOverlap=True)
    chart = (
        alt.Chart(data)
        .mark_bar()
        .encode(
            x=alt.X("value:T", bin=bins, title=x_title, axis=axis),
            y=alt.Y("count()", title="Count of Records"),
            tooltip=[
                alt.Tooltip("value:T", bin=bins, title=x_title, format="%Y-%m-%d %H:%M:%S" if has_time_component(series) else "%Y-%m-%d"),
                alt.Tooltip("count()", title="Count of Records"),
            ],
        )
        .interactive()
    )
    st.altair_chart(chart)


def _render_frequent_values(series: pd.Series, show_time: bool) -> None:
    """Show the 20 most frequent values as an interactive (sortable) table."""
    st.subheader("Most Frequent Values")

    frequent = get_top_frequent_values(series, n=20)
    if frequent.empty:
        st.info("This column has no values to count.")
        return

    date_format = "YYYY-MM-DD HH:mm:ss" if show_time else "YYYY-MM-DD"
    st.dataframe(
        frequent,
        column_config={
            "value": st.column_config.DatetimeColumn("value", format=date_format),
            "occurrence": st.column_config.NumberColumn("occurrence", format="%d"),
            "percentage": st.column_config.NumberColumn("percentage (%)", format="%.4f"),
        },
    )
