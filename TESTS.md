# Verification log — Demo Store API

Tested live on **30 Nov 2026** with the server started as:

```bash
cd fastapi-backend
./venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Base URL in all commands below: `http://127.0.0.1:8001`. The database was
fresh (`store.db` deleted first), so the app seeded its 8 demo products
and 3 demo orders on startup. Every test passed; the two temporary items
created during testing (product id 9, order id 4) were deleted afterwards,
leaving the clean seeded state (8 products, 3 orders).

## Products

| # | Command | Result |
|---|---|---|
| 1 | `curl http://127.0.0.1:8001/health` | **200** `{"status":"ok","service":"demo-store-api"}` |
| 2 | `curl "…/products?limit=3"` | **200** — first 3 seeded products (Demo Notebook $4.99, Demo Coffee Mug $9.99, Demo Desk Lamp $24.99) |
| 3 | `curl "…/products?search=mug"` | **200** — 1 item: Demo Coffee Mug |
| 4 | `curl "…/products?category=electronics&min_price=15&in_stock=true"` | **200** — 2 items: Demo Wireless Mouse $19.99, Demo Headphones $29.99 |
| 5 | `curl …/products/1` | **200** — Demo Notebook, $4.99, stock 120 |
| 6 | `curl …/products/9999` | **404** `{"detail":"Product not found"}` |
| 7 | `curl -X POST …/products -d '{"name":"Test Pencil Case","description":"Demo pencil case for verification","category":"stationery","price":6.49,"stock":10}'` | **201** — created as id 9 |
| 8 | `curl -X PUT …/products/9 -d '{… "price":7.49,"stock":12}'` | **200** — price 7.49, stock 12 |
| 9 | `curl -X PATCH …/products/9 -d '{"stock":5}'` | **200** — stock 5, other fields unchanged |
| 10 | `curl -X POST …/products -d '{"name":"Bad","price":-1,"stock":0}'` | **422** — `price: Input should be greater than or equal to 0` |
| 11 | `curl -X DELETE …/products/9` | **204** (empty body) |
| 12 | `curl …/products/9` (after delete) | **404** `{"detail":"Product not found"}` |

## Orders

| # | Command | Result |
|---|---|---|
| 13 | `curl …/orders` | **200** — 3 seeded orders (Demo Customer A paid $9.98, B pending $19.99, C shipped $39.99), each with `product_name` |
| 14 | `curl -X POST …/orders -d '{"customer_name":"Verification Customer","product_id":1,"quantity":2,"status":"pending"}'` | **201** — id 4, `total` computed server-side as **9.98** (2 × $4.99) |
| 15 | `curl …/orders/4` | **200** — Verification Customer, pending, total 9.98 |
| 16 | `curl "…/orders?status=paid"` | **200** — 1 order (Demo Customer A) |
| 17 | `curl -X PATCH …/orders/4 -d '{"status":"paid"}'` | **200** — status now `paid`, total unchanged at 9.98 |
| 18 | `curl -X DELETE …/orders/4` | **204** (empty body) |
| 19 | `curl …/orders/4` (after delete) | **404** `{"detail":"Order not found"}` |

## Docs & persistence

| # | Command | Result |
|---|---|---|
| 20 | `curl -o /dev/null -w "%{http_code}" …/docs` | **200** — Swagger UI loads |
| 21 | `curl -X POST …/products -d '{"name":"Persistence Check Item","description":"Created before restart to prove SQLite persistence","category":"general","price":1.23,"stock":3}'` | **201** — id 9 |
| 22 | Stop server, restart with the same command, then `curl …/products/9` | **200** — `{"name":"Persistence Check Item","price":1.23,"stock":3,"id":9}` — **data persisted in `store.db` across the restart** |
| 23 | `curl "…/products?limit=100"` after restart | **200** — 9 products (8 seeded + persistence item); `…/orders` → 3 orders |
| 24 | `curl -X DELETE …/products/9` (cleanup) | **204** — back to the clean seeded state: 8 products, 3 orders |

## Summary

- **24 checks, 0 failures.** All CRUD operations, search/filter params,
  404 handling, Pydantic validation (422), Swagger docs, and SQLite
  persistence across a restart verified with curl.
