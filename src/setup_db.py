# src/setup_db.py
import os
import sqlite3
from pathlib import Path

# Resolve paths relative to the project root so the script works from any directory
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "resources" / "store.db"


def setup_database() -> None:
    """Create the SQLite database, define schema, and seed initial product catalog."""
    # Ensure the resources/ folder exists before opening the SQLite file
    os.makedirs(DB_PATH.parent, exist_ok=True)

    # Connect to SQLite (creates store.db if it does not exist)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Create the products table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            rating REAL NOT NULL,
            is_organic INTEGER NOT NULL,
            stock INTEGER NOT NULL
        )
    """)

    # 2. Create the orders table to record purchases made by the AI agent
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Confirmed',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    """)

    # 3. Check if products are already seeded so re-running setup_db.py is idempotent
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        # Sample catalog aligned with the repository's sample queries (honey, snacks, coffee, dairy, grains)
        sample_products = [
            # (name, category, price, rating, is_organic, stock)
            ("Wildflower Raw Organic Honey", "Pantry", 14.99, 4.8, 1, 25),
            ("Manuka Gold Honey", "Pantry", 28.50, 4.9, 1, 12),
            ("Clover Blossom Honey", "Pantry", 9.99, 4.3, 0, 40),
            ("Organic Sea Salt Kale Chips", "Snacks", 5.49, 4.6, 1, 30),
            ("Organic Dark Chocolate Almonds", "Snacks", 8.99, 4.7, 1, 20),
            ("Classic Salted Pretzels", "Snacks", 3.99, 4.2, 0, 50),
            ("Single-Origin Ethiopian Roast Coffee", "Beverages", 16.50, 4.9, 1, 18),
            ("Colombian Medium Roast Beans", "Beverages", 12.99, 4.5, 0, 35),
            ("Unsweetened Organic Almond Milk", "Dairy Alternatives", 4.79, 4.6, 1, 45),
            ("Barista Blend Oat Milk", "Dairy Alternatives", 5.29, 4.8, 0, 30),
            ("Organic Quinoa White & Red Blend", "Grains", 7.49, 4.7, 1, 28),
            ("Sprouted Brown Rice", "Grains", 4.29, 4.4, 1, 40),
            ("Rolled Oats Bulk Pack", "Grains", 3.49, 4.5, 0, 60),
        ]

        # Insert all 6 fields explicitly for each tuple
        cursor.executemany(
            """
            INSERT INTO products (name, category, price, rating, is_organic, stock)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            sample_products
        )
        print(f"Seeded {len(sample_products)} products into {DB_PATH}")
    else:
        print(f"Database already initialized at {DB_PATH}")

    conn.commit()
    conn.close()


if __name__ == "__main__":
    setup_database()