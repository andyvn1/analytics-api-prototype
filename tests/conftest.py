import pytest

from app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


SAMPLE_CSV = b"""name,age,score
Alice,30,88.5
Bob,25,92.0
Carol,,77.3
Dave,40,
"""
