-- Updates products that match by name, adds the rest. Safe to run more than once.
\set ON_ERROR_STOP on
BEGIN;
CREATE TEMP TABLE incoming (
  name text PRIMARY KEY, category text NOT NULL, price float NOT NULL,
  rating float NOT NULL, is_organic boolean NOT NULL, stock int NOT NULL
) ON COMMIT DROP;
\copy incoming FROM '/tmp/products.csv' CSV HEADER

UPDATE products p
SET category = i.category, price = i.price, rating = i.rating,
    is_organic = i.is_organic, stock = i.stock
FROM incoming i
WHERE p.name = i.name;

INSERT INTO products (name, category, price, rating, is_organic, stock)
SELECT name, category, price, rating, is_organic, stock
FROM incoming i
WHERE NOT EXISTS (SELECT 1 FROM products p WHERE p.name = i.name);
COMMIT;
