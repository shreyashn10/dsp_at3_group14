import pandas as pd
import streamlit as st
from tab_df.logics import get_columns_information, get_dataframe_summary, get_rows_preview

def display_dataframe_tab(df: pd.DataFrame) -> None:
    """Display overview metrics, column metadata and interactive row preview."""
    st.subheader("Dataframe")
    summary = get_dataframe_summary(df)
    # A plain 0..n-1 index is hidden by newer Streamlit versions; an explicit integer
    # index keeps the serial-number column visible on every version, as in the brief.
    st.table(summary.set_axis(summary.index.to_numpy(), axis=0))

    st.markdown("#### Columns")
    if df.shape[1] == 0:
        st.warning("This CSV has no columns to display.")
    else:
        columns_info = get_columns_information(df).drop(columns="data_type").rename(columns={"pandas_dtype": "data_type"})
        st.table(columns_info.set_axis(columns_info.index.to_numpy(), axis=0))

    st.markdown("#### Explore Dataframe")
    n_rows = st.slider(
        "Select the number of rows to be displayed",
        min_value=5, max_value=50, value=5, step=1, key="df_number_of_rows",)

    method = st.radio(
        "Exploration Method", ["Head", "Tail", "Sample"],
        horizontal=True, key="df_exploration_method",)
    
    st.markdown("#### Top Rows of Selected Table")
    if df.empty:
        st.warning("The uploaded CSV contains no data rows.")
    else:
        st.dataframe(get_rows_preview(df, n_rows, method), width='stretch')
