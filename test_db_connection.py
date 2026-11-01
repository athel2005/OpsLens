
from sqlalchemy import text
from src.database.connection import engine

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), COUNT(*) FROM retail_sales")
        )
        database_name, row_count = result.fetchone()

        print(f"Connected to database: {database_name}")
        print(f"Rows in retail_sales: {row_count}")

except Exception as error:
    print(f"Database connection failed: {error}")
