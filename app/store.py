"""In-memory dataset store shared across requests."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict

import pandas as pd


@dataclass
class DatasetMeta:
    dataset_id: str
    filename: str
    rows: int
    cols: int
    columns: list[str]
    created_at: str
    df: pd.DataFrame = field(repr=False)


# Module-level singleton — safe for single-process gunicorn workers
_store: Dict[str, DatasetMeta] = {}


def save_dataset(dataset_id: str, filename: str, df: pd.DataFrame) -> DatasetMeta:
    meta = DatasetMeta(
        dataset_id=dataset_id,
        filename=filename,
        rows=len(df),
        cols=len(df.columns),
        columns=df.columns.tolist(),
        created_at=datetime.now(timezone.utc).isoformat(),
        df=df,
    )
    _store[dataset_id] = meta
    return meta


def get_dataset(dataset_id: str) -> DatasetMeta | None:
    return _store.get(dataset_id)


def list_datasets() -> list[DatasetMeta]:
    return list(_store.values())
