import pandas as pd
import streamlit as st
from tab_df.logics import get_columns_information, get_dataframe_summary, get_rows_preview

def display_dataframe_tab(df: pd.DataFrame) -> None:
    """Display overview metrics, column metadata and interactive row preview."""
    st.subheader("DataFrame")
    st.markdown("#### Dataset overview")
    st.table(get_dataframe_summary(df))

    st.markdown("#### Columns")
    if df.shape[1] == 0:
        st.warning("This CSV has no columns to display.")
    else:
        st.table(get_columns_information(df))

    st.markdown("#### Explore DataFrame")
    n_rows = st.slider(
        "Select the number of rows to be displayed",
        min_value=5, max_value=50, value=5, step=1, key="df_number_of_rows",)

    method = st.radio(
        "Exploration method", ["Head", "Tail", "Sample"],
        horizontal=True, key="df_exploration_method",)
    
    st.markdown("#### Rows of selected table")
    if df.empty:
        st.warning("The uploaded CSV contains no data rows.")
    else:
        st.dataframe(get_rows_preview(df, n_rows, method), use_container_width=True)
