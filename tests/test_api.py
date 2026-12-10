import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.app import app, feature_encoders, target_encoder  # noqa: E402


@pytest.fixture()
def client():
    app.config.update(TESTING=True)
    with app.test_client() as c:
        yield c


def _valid_payload(**overrides):
    payload = {
        "product_category": "Electronics",
        "age": 24,
        "target_geography": "Nationwide",
        "brand_awareness": "New",
        "price": 4999,
        "budget": 250000,
    }
    payload.update(overrides)
    return payload


def test_health_returns_ok(client):
    assert client.get("/").status_code == 200


def test_predict_returns_known_platform(client):
    res = client.post("/predict", json=_valid_payload())
    assert res.status_code == 200
    body = res.get_json()
    assert body["recommended_platform"] in set(target_encoder.classes_)


def test_predict_alias_skin_care(client):
    res = client.post("/predict", json=_valid_payload(product_category="Skin Care"))
    aliased = client.post("/predict", json=_valid_payload(product_category="Skincare"))
    assert res.status_code == 200
    assert res.get_json() == aliased.get_json()


def test_rejects_unknown_category(client):
    res = client.post("/predict", json=_valid_payload(product_category="Nonsense"))
    assert res.status_code == 400
    assert "Nonsense" in res.get_json()["error"]


def test_rejects_age_out_of_range(client):
    res = client.post("/predict", json=_valid_payload(age=12))
    assert res.status_code == 400


def test_keeps_fractional_price(client):
    # Price bands are "1-9" and "10-99": a fractional 9.99 must land in "1-9"
    # rather than falling into the gap between 9 and 10.
    for price in (9.99, 99.99):
        res = client.post("/predict", json=_valid_payload(price=price))
        assert res.status_code == 200, res.get_json()
        assert res.get_json()["recommended_platform"] in set(target_encoder.classes_)


def test_rejects_negative_price(client):
    res = client.post("/predict", json=_valid_payload(price=-5))
    assert res.status_code == 400


def test_rejects_non_numeric_input(client):
    res = client.post("/predict", json=_valid_payload(price="cheap"))
    assert res.status_code == 400


def test_rejects_nan_input(client):
    res = client.post("/predict", json=_valid_payload(price=None))
    assert res.status_code == 400


def test_rejects_non_object_body(client):
    res = client.post("/predict", json=[1, 2, 3])
    assert res.status_code == 400
