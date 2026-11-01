
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_analytics_summary():
    response = client.get("/analytics/summary")

    assert response.status_code == 200

    data = response.json()
    assert data["total_rows"] == 526052
    assert data["total_invoices"] == 20726
    assert data["total_revenue"] > 0
    assert data["average_order_value"] > 0


def test_top_products():
    response = client.get("/analytics/top-products")

    assert response.status_code == 200

    data = response.json()
    assert len(data["top_products"]) == 10
    assert data["top_products"][0]["total_revenue"] >= (
        data["top_products"][-1]["total_revenue"]
    )


def test_monthly_revenue():
    response = client.get("/analytics/monthly-revenue")

    assert response.status_code == 200

    data = response.json()
    assert len(data["monthly_revenue"]) == 13
    assert data["monthly_revenue"][0]["month"] == "2010-12"
    assert data["monthly_revenue"][-1]["month"] == "2011-12"


def test_countries():
    response = client.get("/analytics/countries")

    assert response.status_code == 200

    data = response.json()
    assert len(data["countries"]) == 10
    assert data["countries"][0]["country"] == "United Kingdom"
