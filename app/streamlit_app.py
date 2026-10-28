"""Main entry point for the CSV Explorer app.

Run from the project root with:
    python -m streamlit run app/streamlit_app.py
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Make the project root importable, so the tab_* packages are found when the
# app is started with:  streamlit run app/streamlit_app.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tab_df.display import display_dataframe_tab
from tab_numeric.display import render_numeric_tab
from tab_text.display import display_text_tab
from tab_date.display import display_datetime_tab

st.set_page_config(
    page_title="CSV Explorer",
    page_icon="📊",
    layout="wide",)

st.title("CSV Explorer")

with st.expander("Streamlit application for performing data exploration on a CSV", expanded=True):
    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=["csv"],)

if uploaded_file is None:
    st.info("Upload a CSV file to begin.")
else:
    try:
        df = pd.read_csv(uploaded_file, low_memory=False)

        st.success(
            f"Loaded {df.shape[0]:,} rows and {df.shape[1]:,} columns."
        )

        tab_df, tab_numeric, tab_text, tab_date = st.tabs(
            [
                "DataFrame",
                "Numeric Serie",
                "Text Serie",
                "Datetime Serie",
            ]
        )

        with tab_df:
            display_dataframe_tab(df)

        with tab_numeric:
            render_numeric_tab(df)

        with tab_text:
            display_text_tab(df)

        with tab_date:
            display_datetime_tab(df)

    except UnicodeDecodeError:
        st.error("Could not decode this file. Please upload a UTF-8 encoded CSV.")
    except pd.errors.EmptyDataError:
        st.error("The uploaded CSV is empty or has no readable columns.")
    except pd.errors.ParserError as exc:
        st.error(f"Could not parse the CSV. Check its formatting. Details: {exc}")
    except Exception as exc:
        st.error(f"Could not read this CSV: {exc}")