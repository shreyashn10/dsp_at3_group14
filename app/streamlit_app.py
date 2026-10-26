import sys
from pathlib import Path

import streamlit as st
import pandas as pd

# Make the project root importable, so the tab_* packages are found when the
# app is started with:  streamlit run app/streamlit_app.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tab_df.display import display_dataframe_tab
from tab_numeric.display import render_numeric_tab
from tab_text.display import display_text_tab

# Datetime tab is optional until the teammate's files arrive.
try:
    from tab_date.display import display_datetime_tab
except (ImportError, ModuleNotFoundError):
    display_datetime_tab = None


st.set_page_config(
    page_title="CSV Explorer",
    page_icon="📊",
    layout="wide",)

st.title("CSV Explorer")
st.caption("Explore your CSV data using different tabs.")

uploaded_file = st.file_uploader(
    "Upload your CSV file",
    type=["csv"],)

if uploaded_file is None:
    st.info("Upload a CSV file to get started.")

else:
    try:
        df = pd.read_csv(uploaded_file, low_memory=False)

        st.success(
            f"Loaded {df.shape[0]:,} rows and "
            f"{df.shape[1]:,} columns.")

        tab_df, tab_numeric, tab_text, tab_date = st.tabs(
            [
                "DataFrame",
                "Numeric Serie",
                "Text Serie",
                "Datetime Serie",])

        with tab_df:
            display_dataframe_tab(df)

        with tab_numeric:
            render_numeric_tab(df)

        with tab_text:
            display_text_tab(df)

        with tab_date:
            if display_datetime_tab is not None:
                display_datetime_tab(df)
            else:
                st.info(
                    "Datetime functionality is not available yet. "
                    "Add your teammate's tab_date files to enable it."
                )

    except UnicodeDecodeError:
        st.error("Could not read the file encoding. Try a UTF-8 CSV.")

    except pd.errors.EmptyDataError:
        st.error("The uploaded CSV is empty.")

    except pd.errors.ParserError as exc:
        st.error(f"Could not parse the CSV: {exc}")

    except Exception as exc:
        st.error(f"An error occurred: {exc}")