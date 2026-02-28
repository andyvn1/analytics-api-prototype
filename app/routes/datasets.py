from flask import Blueprint, jsonify

from app.errors import error_response
from app.store import get_dataset, list_datasets

datasets_bp = Blueprint("datasets", __name__)


@datasets_bp.get("/datasets")
def datasets_list():
    entries = [
        {
            "dataset_id": m.dataset_id,
            "filename": m.filename,
            "rows": m.rows,
            "cols": m.cols,
            "created_at": m.created_at,
        }
        for m in list_datasets()
    ]
    return jsonify({"datasets": entries, "count": len(entries)})


@datasets_bp.get("/datasets/<dataset_id>/summary")
def dataset_summary(dataset_id: str):
    meta = get_dataset(dataset_id)
    if meta is None:
        return error_response(f"Dataset '{dataset_id}' not found.", 404)

    numeric_df = meta.df.select_dtypes(include="number")
    if numeric_df.empty:
        stats = {}
    else:
        desc = numeric_df.describe().to_dict()
        # Round floats for clean JSON
        stats = {
            col: {k: round(v, 6) for k, v in col_stats.items()}
            for col, col_stats in desc.items()
        }

    return jsonify(
        {
            "dataset_id": dataset_id,
            "rows": meta.rows,
            "cols": meta.cols,
            "numeric_summary": stats,
        }
    )


@datasets_bp.get("/datasets/<dataset_id>/missing")
def dataset_missing(dataset_id: str):
    meta = get_dataset(dataset_id)
    if meta is None:
        return error_response(f"Dataset '{dataset_id}' not found.", 404)

    missing_counts = meta.df.isna().sum().to_dict()
    missing_pct = (meta.df.isna().mean() * 100).round(2).to_dict()

    columns = [
        {
            "column": col,
            "missing_count": int(missing_counts[col]),
            "missing_pct": float(missing_pct[col]),
        }
        for col in meta.df.columns
    ]

    return jsonify(
        {
            "dataset_id": dataset_id,
            "rows": meta.rows,
            "columns": columns,
        }
    )
