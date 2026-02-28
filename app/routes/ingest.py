import uuid

from flask import Blueprint, jsonify, request

from app.errors import error_response
from app.preprocessing import load_and_clean
from app.store import save_dataset

ingest_bp = Blueprint("ingest", __name__)

ALLOWED_EXTENSIONS = {"csv"}


def _allowed(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@ingest_bp.post("/ingest")
def ingest():
    if "file" not in request.files:
        return error_response("No file field in request.", 400)

    file = request.files["file"]

    if file.filename == "":
        return error_response("No file selected.", 400)

    if not _allowed(file.filename):
        return error_response("Only CSV files are accepted.", 415)

    file_bytes = file.read()
    if not file_bytes:
        return error_response("Uploaded file is empty.", 400)

    try:
        df = load_and_clean(file_bytes)
    except Exception as exc:
        return error_response(f"Failed to parse CSV: {exc}", 422)

    if df.empty:
        return error_response("CSV contains no data rows after cleaning.", 422)

    dataset_id = str(uuid.uuid4())
    meta = save_dataset(dataset_id, file.filename, df)

    return jsonify(
        {
            "dataset_id": meta.dataset_id,
            "filename": meta.filename,
            "rows": meta.rows,
            "cols": meta.cols,
            "created_at": meta.created_at,
        }
    ), 201
