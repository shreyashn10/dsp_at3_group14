import altair as alt
import pandas as pd
import streamlit as st

from .logics import get_text_columns, text_statistics, value_frequencies


def display_text_tab(df: pd.DataFrame) -> None:
    """Render the text-series exploration interface inside the active Streamlit tab."""
    text_columns = get_text_columns(df)
    if not text_columns:
        st.info("No text columns found in this dataset.")
        return

    selected_column = st.selectbox("Which text column do you want to explore", text_columns)
    series = df[selected_column]

    st.subheader("Text Column")
    stats_table = text_statistics(series)
    # Explicit integer index: newer Streamlit hides a plain 0..n-1 index in st.table.
    st.table(stats_table.set_axis(stats_table.index.to_numpy(), axis=0))

    frequencies = value_frequencies(series)
    st.subheader("Bar Chart")
    if frequencies.empty:
        st.info("No non-missing text values to display.")
        return

    chart = (
        alt.Chart(frequencies)
        .mark_bar()
        .encode(
            x=alt.X("value:N", sort="-y", title=selected_column),
            y=alt.Y("occurrence:Q", title="Count of Records"),
            tooltip=[
                alt.Tooltip("value:N", title="value"),
                alt.Tooltip("occurrence:Q", title="occurrence"),
                alt.Tooltip("percentage:Q", format=".4f", title="percentage"),
            ],
        )
        .interactive()
    )
    st.altair_chart(chart)

    st.subheader("Most Frequent Values")
    st.dataframe(
        frequencies.head(20),
        width='stretch',
        column_config={
            "percentage": st.column_config.NumberColumn("percentage", format="%.4f"),
        },
    )
