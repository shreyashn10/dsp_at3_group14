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
            tooltip=[
                "Value:N",
                "Occurrences:Q",
                alt.Tooltip("Percentage:Q", format=".4f")
            ],
        )
        .interactive()
    )

    st.altair_chart(chart, use_container_width=True)

    st.markdown("#### Top 20 most frequent values")
    st.dataframe(
        frequencies.head(20),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Percentage": st.column_config.NumberColumn(
                "Percentage",
                format="%.4f"
            )
        }
    )

    st.caption(
        "Proportions are calculated using non-missing values and rounded to 4 decimal places."
    )

