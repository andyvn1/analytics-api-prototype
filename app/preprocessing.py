"""Pandas preprocessing pipeline applied to every ingested CSV."""
from __future__ import annotations

import io

import pandas as pd


def load_and_clean(file_bytes: bytes) -> pd.DataFrame:
    """Read CSV bytes and apply standard cleaning steps."""
    df = pd.read_csv(io.BytesIO(file_bytes))

    # 1. Trim whitespace from column names
    df.columns = [c.strip() for c in df.columns]

    # 2. Drop rows that are entirely NaN
    df.dropna(how="all", inplace=True)

    # 3. Attempt numeric conversion for object columns
    for col in df.select_dtypes(include="object").columns:
        converted = pd.to_numeric(df[col].str.strip(), errors="coerce")
        # Only replace column if conversion succeeded for >50 % of non-null values
        non_null = df[col].notna().sum()
        if non_null > 0 and converted.notna().sum() / non_null > 0.5:
            df[col] = converted

    df.reset_index(drop=True, inplace=True)
    return df
