"""Data coercion helpers."""

import json
import os

import pandas as pd


def as_system(data) -> dict:
    """Coerce a supported input into the columnar dict allotax expects.

    Accepts:
        - a path to a .json data file containing a list of records,
        - a pandas DataFrame with 'types' and 'counts' columns,
        - a list of records (dicts with 'types' and 'counts' keys),
        - an already-columnar dict with 'types' and 'counts' lists.

    Returns:
        Dict with 'types' (list[str]) and 'counts' (list[float]).
    """
    if isinstance(data, (str, os.PathLike)):
        try:
            with open(data, encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError:
            raise ValueError(
                f"Invalid JSON structure in {data}. File should be "
                "a .json wherein the data is a list of dictionaries."
            )
    try:
        df = pd.DataFrame(data)
    except ValueError as error:
        raise ValueError(
            "data must be a path to a .json file, a pandas DataFrame, a list of "
            "records, or a dict with 'types' and 'counts'"
        ) from error
    missing = {"types", "counts"} - set(df.columns)
    if missing:
        raise ValueError(f"data is missing required column(s): {sorted(missing)}")
    # DataFrames may hold NaN types (read_csv parses words like "null" as NaN),
    # but in records a null means a key is missing.
    if not isinstance(data, pd.DataFrame) and df[["types", "counts"]].isna().any(axis=None):
        raise ValueError("every record needs both 'types' and 'counts'")
    return {
        "types": [str(t) for t in df["types"]],
        "counts": df["counts"].astype(float).tolist(),
    }


# For RTD data without a plot, call the Rust bindings directly:
#   import allotax
#   allotax.rank_turbulence_divergence(as_system(data1), as_system(data2), 0.17)
# See the README and examples.ipynb.
