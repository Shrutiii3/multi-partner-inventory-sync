import os
import psycopg
from dotenv import load_dotenv
load_dotenv()


def save_catalog(items, rejected):
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                shop       TEXT NOT NULL,
                id         TEXT NOT NULL,
                name       TEXT NOT NULL,
                price      NUMERIC(10, 2) NOT NULL CHECK (price > 0),
                in_stock   BOOLEAN NOT NULL DEFAULT TRUE,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (shop, id)
            )
        """)

        for item in items:
            conn.execute(
                """
                INSERT INTO items (shop, id, name, price, in_stock)
                VALUES (%(shop)s, %(id)s, %(name)s, %(price)s, %(in_stock)s)
                ON CONFLICT (shop, id)
                DO UPDATE SET
                    name = EXCLUDED.name,
                    price = EXCLUDED.price,
                    in_stock = EXCLUDED.in_stock,
                    updated_at = CURRENT_TIMESTAMP
                """,
                item,
            )

        conn.execute("""
            CREATE TABLE IF NOT EXISTS rejects (
                shop        TEXT NOT NULL,
                id          TEXT NOT NULL DEFAULT '',
                name        TEXT NOT NULL,
                reason      TEXT NOT NULL,
                rejected_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (shop, id, name, reason)
            )
        """)

        for reject in rejected:
            conn.execute(
                """
                INSERT INTO rejects (shop, id, name, reason)
                VALUES (%(shop)s, %(id)s, %(name)s, %(reason)s)
                ON CONFLICT DO NOTHING
                """,
                reject,
            )

        total = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        print(f"Items in database: {total}")
        print(f"Rejected in this run: {len(rejected)}")