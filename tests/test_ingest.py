import io

from tests.conftest import SAMPLE_CSV


def _upload(client, data: bytes, filename: str = "test.csv"):
    return client.post(
        "/ingest",
        data={"file": (io.BytesIO(data), filename)},
        content_type="multipart/form-data",
    )


# ---------------------------------------------------------------------------
# Happy-path
# ---------------------------------------------------------------------------

def test_ingest_happy_path(client):
    resp = _upload(client, SAMPLE_CSV)
    assert resp.status_code == 201
    body = resp.get_json()
    assert "dataset_id" in body
    assert body["rows"] == 4      # 4 data rows (no fully-empty row)
    assert body["cols"] == 3      # name, age, score
    assert body["filename"] == "test.csv"


def test_ingest_dataset_appears_in_list(client):
    resp = _upload(client, SAMPLE_CSV)
    dataset_id = resp.get_json()["dataset_id"]

    list_resp = client.get("/datasets")
    assert list_resp.status_code == 200
    ids = [d["dataset_id"] for d in list_resp.get_json()["datasets"]]
    assert dataset_id in ids


def test_ingest_summary_has_numeric_stats(client):
    resp = _upload(client, SAMPLE_CSV)
    dataset_id = resp.get_json()["dataset_id"]

    summ = client.get(f"/datasets/{dataset_id}/summary")
    assert summ.status_code == 200
    body = summ.get_json()
    assert "numeric_summary" in body
    # age and score should be present
    assert "age" in body["numeric_summary"]
    assert "score" in body["numeric_summary"]


def test_ingest_missing_report(client):
    resp = _upload(client, SAMPLE_CSV)
    dataset_id = resp.get_json()["dataset_id"]

    miss = client.get(f"/datasets/{dataset_id}/missing")
    assert miss.status_code == 200
    cols = {c["column"]: c for c in miss.get_json()["columns"]}
    # Carol has no age, Dave has no score
    assert cols["age"]["missing_count"] == 1
    assert cols["score"]["missing_count"] == 1


# ---------------------------------------------------------------------------
# Error cases
# ---------------------------------------------------------------------------

def test_ingest_no_file_returns_400(client):
    resp = client.post("/ingest")
    assert resp.status_code == 400


def test_ingest_wrong_extension_returns_415(client):
    resp = _upload(client, b"hello", filename="data.txt")
    assert resp.status_code == 415


def test_ingest_empty_file_returns_400(client):
    resp = _upload(client, b"")
    assert resp.status_code == 400


def test_dataset_not_found_returns_404(client):
    resp = client.get("/datasets/nonexistent-id/summary")
    assert resp.status_code == 404
