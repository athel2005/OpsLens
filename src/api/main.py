
from fastapi import FastAPI
from sqlalchemy import text

from src.database.connection import engine

app = FastAPI(
    title="OpsLens API",
    description="Business analytics API for online retail data",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "message": "Welcome to OpsLens API",
        "status": "running",
    }


@app.get("/analytics/summary")
def get_summary():
    query = text("""
        SELECT
            COUNT(*) AS total_rows,
            COUNT(DISTINCT invoice_no) AS total_invoices,
            COALESCE(SUM(revenue), 0) AS total_revenue,
            COALESCE(
                SUM(revenue) / NULLIF(COUNT(DISTINCT invoice_no), 0),
                0
            ) AS average_order_value
        FROM retail_sales
    """)

    with engine.connect() as connection:
        result = connection.execute(query).mappings().one()

    return {
        "total_rows": result["total_rows"],
        "total_invoices": result["total_invoices"],
        "total_revenue": round(float(result["total_revenue"]), 2),
        "average_order_value": round(
            float(result["average_order_value"]), 2
        ),
    }


@app.get("/analytics/top-products")
def get_top_products():
    query = text("""
        SELECT
            description AS product_name,
            SUM(quantity) AS quantity_sold,
            ROUND(SUM(revenue), 2) AS total_revenue
        FROM retail_sales
        WHERE description IS NOT NULL
        GROUP BY description
        ORDER BY total_revenue DESC
        LIMIT 10
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return {
        "top_products": [
            {
                "product_name": row["product_name"],
                "quantity_sold": row["quantity_sold"],
                "total_revenue": float(row["total_revenue"]),
            }
            for row in results
        ]
    }


@app.get("/analytics/monthly-revenue")
def get_monthly_revenue():
    query = text("""
        SELECT
            TO_CHAR(invoice_date, 'YYYY-MM') AS month,
            ROUND(SUM(revenue), 2) AS total_revenue
        FROM retail_sales
        GROUP BY TO_CHAR(invoice_date, 'YYYY-MM')
        ORDER BY month
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return {
        "monthly_revenue": [
            {
                "month": row["month"],
                "total_revenue": float(row["total_revenue"]),
            }
            for row in results
        ]
    }


@app.get("/analytics/countries")
def get_country_analytics():
    query = text("""
        SELECT
            country,
            COUNT(DISTINCT invoice_no) AS total_invoices,
            ROUND(SUM(revenue), 2) AS total_revenue
        FROM retail_sales
        GROUP BY country
        ORDER BY total_revenue DESC
        LIMIT 10
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return {
        "countries": [
            {
                "country": row["country"],
                "total_invoices": row["total_invoices"],
                "total_revenue": float(row["total_revenue"]),
            }
            for row in results
        ]
    }
