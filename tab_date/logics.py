"""
Datetime Series tab: data-processing logic 
"""

import warnings
from typing import Dict, List, Optional, Tuple, Union

import pandas as pd

SPECIAL_DATE_1900 = pd.Timestamp("1900-01-01")
SPECIAL_DATE_1970 = pd.Timestamp("1970-01-01")


def get_datetime_columns(df: pd.DataFrame) -> List[str]:
    """
    Return the names of the columns that already have a datetime dtype.
    """
    if df is None or df.empty:
        return []

    return [
        column
        for column in df.columns
        if pd.api.types.is_datetime64_any_dtype(df[column].dtype)
    ]


def get_text_columns(df: pd.DataFrame) -> List[str]:
    """
    Return the names of the text columns (object or string dtype).
    """
    if df is None or df.empty:
        return []

    text_df = df.select_dtypes(include=["object", "string"])
    return list(text_df.columns)


def get_date_candidate_columns(df: pd.DataFrame) -> Tuple[List[str], bool]:
    """
    Return the columns the user can choose from in the Datetime tab.
    """
    datetime_columns = get_datetime_columns(df)
    if datetime_columns:
        return datetime_columns, False
    return get_text_columns(df), True


def _parse_dates(series: pd.Series, utc: bool = False) -> pd.Series:
    """
    Run pd.to_datetime, turning unreadable values into NaT.
    """
    with warnings.catch_warnings():
        # Pandas warns when guessing formats per value (UserWarning) and,
        # in 2.x, about mixed timezones (FutureWarning); both are handled here.
        warnings.simplefilter("ignore", UserWarning)
        warnings.simplefilter("ignore", FutureWarning)
        return pd.to_datetime(series, errors="coerce", format="mixed", utc=utc)


def convert_to_datetime(series: pd.Series) -> pd.Series:
    """
    Convert a column to a timezone-naive datetime column.
    """
    if pd.api.types.is_datetime64_any_dtype(series.dtype):
        converted = series.copy()
    else:
        try:
            converted = _parse_dates(series)
        except ValueError:
            # Newer pandas raises on mixed timezone offsets: unify them in UTC.
            converted = _parse_dates(series, utc=True)

        if not pd.api.types.is_datetime64_any_dtype(converted.dtype):
            # Older pandas returns mixed timezone offsets as plain objects.
            converted = _parse_dates(series, utc=True)

    if getattr(converted.dt, "tz", None) is not None:
        converted = converted.dt.tz_convert("UTC").dt.tz_localize(None)

    return converted


def count_unparseable_values(original: pd.Series, converted: pd.Series) -> int:
    """
    Count values that were present but could not be read as dates.
    """
    return int((original.notna() & converted.isna()).sum())


def _to_timestamp_or_none(value) -> Optional[pd.Timestamp]:
    """
    Return a Pandas Timestamp, or None if the value is missing (NaT).
    """
    if pd.isna(value):
        return None
    return pd.Timestamp(value)


def compute_datetime_stats(
    series: pd.Series,
    today: Optional[pd.Timestamp] = None,
) -> Dict[str, Union[int, pd.Timestamp, None]]:
    """
    Calculate the nine summary statistics for one datetime column.
    """
    if today is None:
        today = pd.Timestamp.today()
    today = pd.Timestamp(today).normalize()

    dates = series.dropna()                # only the real dates
    day_of_week = dates.dt.dayofweek       # Monday = 0 ... Sunday = 6
    days = dates.dt.normalize()            # drop the time: 13:45 -> 00:00

    return {
        "unique_values": int(dates.nunique()),
        "missing_values": int(series.isna().sum()),
        "min_date": _to_timestamp_or_none(dates.min()),
        "max_date": _to_timestamp_or_none(dates.max()),
        "weekend_dates": int((day_of_week >= 5).sum()),
        "weekday_dates": int((day_of_week < 5).sum()),
        "future_dates": int((days > today).sum()),
        "rows_1900": int((days == SPECIAL_DATE_1900).sum()),
        "rows_1970": int((days == SPECIAL_DATE_1970).sum()),
    }


def get_top_frequent_values(series: pd.Series, n: int = 20) -> pd.DataFrame:
    """
    Return the n most frequent values of a datetime column.
    """
    counts = series.value_counts(dropna=True)
    total = counts.sum()

    table = counts.rename_axis("value").reset_index(name="occurrence")
    table["percentage"] = table["occurrence"] / total * 100 if total > 0 else 0.0

    table = table.sort_values(["occurrence", "value"], ascending=[False, True])
    return table.head(n).reset_index(drop=True)


def prepare_histogram_data(series: pd.Series) -> pd.DataFrame:
    """
    Return the dates of a column in a form ready for a histogram.
    """
    return pd.DataFrame({"value": series.dropna().reset_index(drop=True)})


def has_time_component(series: pd.Series) -> bool:
    """
    Return True if any date in the column has a time other than midnight.
    """
    dates = series.dropna()
    if dates.empty:
        return False
    return bool((dates != dates.dt.normalize()).any())
