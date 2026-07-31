import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal, engine
from app.models import Base, Price

@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    db.query(Price).delete()
    db.commit()
    db.close()

    yield TestClient(app)

    db = SessionLocal()
    db.query(Price).delete()
    db.commit()
    db.close()

def test_get_prices_empty(client):
    response = client.get("/prices?ticker=BTC_USD")
    assert response.status_code == 200
    assert response.json() == []

def test_get_last_price_not_found(client):
    response = client.get("/last_price?ticker=BTC_USD")
    assert response.status_code == 404

def test_get_price_by_date_empty(client):
    response = client.get("/price_by_date?ticker=BTC_USD&date=2026-07-31")
    assert response.status_code == 200
    assert response.json() == []