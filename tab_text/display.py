import altair as alt
import pandas as pd
import streamlit as st

from .logics import get_text_columns, text_statistics, value_frequencies


def display_text_tab(df: pd.DataFrame) -> None:
    """Render the text-series exploration interface inside the active Streamlit tab."""
    st.subheader("Text Serie Analysis")
    text_columns = get_text_columns(df)
    if not text_columns:
        st.info("No text columns found in this dataset.")
        return

    selected_column = st.selectbox("Select a text column", text_columns)
    series = df[selected_column]

    st.markdown("#### Text statistics")
    st.table(text_statistics(series))

    frequencies = value_frequencies(series)
    st.markdown("#### Occurrences by value")
    if frequencies.empty:
        st.info("No non-missing text values to display.")
        return

    chart = (
        alt.Chart(frequencies)
        .mark_bar()
        .encode(
            x=alt.X("Value:N", sort="-y", title="Text value"),
            y=alt.Y("Occurrences:Q", title="Occurrences"),
            tooltip=["Value:N", "Occurrences:Q", alt.Tooltip("Percentage:Q", format=".2f")],
        )
        .interactive()
    )
    st.altair_chart(chart, use_container_width=True)

    st.markdown("#### Top 20 most frequent values")
    st.dataframe(frequencies.head(20), use_container_width=True, hide_index=True)
    st.caption("Percentages use all rows in the selected column, including missing rows, as the denominator.")
