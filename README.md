# CSV Explorer (dsp_at3_group14)

An interactive web application, built with Python and Streamlit, for exploring a CSV
file. Upload a dataset and the app gives you an overview of the data and a closer look
at its numeric, text and datetime columns through four tabs.

## What the app does

After a CSV file is uploaded, four tabs are shown:

| Tab | What it shows |
|---|---|
| **DataFrame** | Number of rows and columns, duplicated rows, rows with missing values, a table of columns with their type and memory usage, and an interactive preview of the data (5 to 50 rows, using head, tail or a random sample). |
| **Numeric Serie** | Choose a numeric column. Shows the number of unique, missing, zero and negative values, the average, standard deviation, minimum, maximum and median, an interactive Altair histogram, and a table of the 20 most frequent values with their occurrences and percentage. |
| **Text Serie** | Choose a text column. Shows text statistics (unique, missing, empty, whitespace-only, lowercase-only, uppercase-only, alphabetic-only and digit-only values, and the mode), an interactive Altair bar chart of occurrences, and a table of the 20 most frequent values. |
| **Datetime Serie** | Choose a datetime column (text columns are converted when needed). Shows date statistics such as the minimum and maximum date, weekend and weekday counts, future dates and the special dates 1900-01-01 and 1970-01-01, an interactive Altair histogram, and a table of the 20 most frequent values. |

## Requirements

- Python 3.9 or newer
- The packages listed in `requirements.txt` (Streamlit, Altair and pandas)

The application was tested on:

| Python | Streamlit | Altair | pandas |
|---|---|---|---|
| 3.9 | 1.50.0 | 5.5.0 | 2.3.3 |
| 3.12 | 1.66.1 | 6.3.0 | 3.1.0 |
| 3.13 | 1.63.0 | 6.2.2 | 3.0.5 |

## Installation

Run these commands from the project folder (the one that contains `requirements.txt`).

```bash
# 1. (Recommended) create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate          # on Windows: .venv\Scripts\activate

# 2. Install the dependencies
pip install -r requirements.txt
```

## Running the application

From the project folder:

```bash
streamlit run app/streamlit_app.py
```

Streamlit prints a local address (usually http://localhost:8501) and opens it in your
browser. Use the **Upload your CSV file** box to load a dataset; the four tabs appear
once a file has been loaded.

## Project structure

```
dsp_at3_group14/
├── README.md
├── requirements.txt
├── app/
│   └── streamlit_app.py      # main app: file upload and the four tabs
├── tab_df/                   # DataFrame tab
│   ├── display.py            # Streamlit interface
│   └── logics.py             # calculations
├── tab_numeric/              # Numeric Serie tab
│   ├── display.py
│   └── logics.py
├── tab_text/                 # Text Serie tab
│   ├── display.py
│   └── logics.py
└── tab_date/                 # Datetime Serie tab
    ├── display.py
    └── logics.py
```

Each tab is split in two files: `logics.py` holds the data calculations and has no
Streamlit code, and `display.py` builds the user interface and calls the functions in
`logics.py`. `app/streamlit_app.py` reads the uploaded CSV once with pandas and passes
the same DataFrame to every tab.

## Troubleshooting

- **`ModuleNotFoundError` for a `tab_...` package:** start the app from the project
  folder with the command above.
- **The CSV cannot be read:** the app expects a UTF-8 encoded CSV file. An empty file
  or a file that cannot be parsed shows an error message instead of the tabs.
