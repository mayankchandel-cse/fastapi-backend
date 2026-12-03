# Demo Store API — FastAPI Back-End

A REST API for a small store, built as a portfolio project for Mayank Chandel.
It provides auth-free CRUD for **products** and **orders**, backed by SQLite,
with search/filter query parameters and a health check. All data is generic
**demo data** (a "Demo Store" with sample products and sample customers) —
no real clients, products, or prices.

## Stack

- **Python 3.12** · **FastAPI 0.165** · **Uvicorn 0.55** (ASGI server)
- **SQLAlchemy 2.1** (ORM) · **Pydantic 2.14** (request validation / response models)
- **SQLite** (`store.db`, created automatically on first run)

## Project layout

```
fastapi-backend/
├── app/
│   ├── __init__.py
│   ├── main.py       # FastAPI app, all routes (products + orders + health)
│   ├── models.py     # SQLAlchemy models: Product, Order
│   ├── schemas.py    # Pydantic request/response models
│   ├── database.py   # SQLite engine, session factory, get_db dependency
│   └── seed.py       # Generic demo data (8 products, 3 orders)
├── requirements.txt
├── .gitignore
├── README.md
└── TESTS.md          # Full curl verification log
```

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | `{"status": "ok", "service": "demo-store-api"}` |
| GET | `/` | API info + link to `/docs` |
| GET | `/products` | List products — filters: `search`, `category`, `min_price`, `max_price`, `in_stock`, `skip`, `limit` |
| GET | `/products/{id}` | Get one product (404 if missing) |
| POST | `/products` | Create a product → **201** |
| PUT | `/products/{id}` | Full update |
| PATCH | `/products/{id}` | Partial update |
| DELETE | `/products/{id}` | Delete → **204** |
| GET | `/orders` | List orders — filters: `status`, `customer`, `product_id`, `skip`, `limit` |
| GET | `/orders/{id}` | Get one order (includes `product_name`) |
| POST | `/orders` | Create an order → **201**; `total` is computed from the product price × quantity |
| PUT | `/orders/{id}` | Full update (total recomputed) |
| PATCH | `/orders/{id}` | Partial update (e.g. change `status`) |
| DELETE | `/orders/{id}` | Delete → **204** |

Order `status` must be one of `pending`, `paid`, `shipped`, `cancelled`.
Interactive docs (Swagger UI) are at **`/docs`**.

## How to run

```bash
cd fastapi-backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Then open http://127.0.0.1:8000/docs (or `curl http://127.0.0.1:8000/health`).

On first start the app creates `store.db` and seeds it with the demo data
(8 products, 3 orders). Seeding only runs when the products table is empty,
so data you create persists across restarts. To re-seed from scratch, stop
the server, delete `store.db`, and start again. To seed explicitly:
`python -m app.seed`.

## Example requests

```bash
# Search + filter
curl "http://127.0.0.1:8000/products?search=mug"
curl "http://127.0.0.1:8000/products?category=electronics&min_price=15&in_stock=true"

# Create a product
curl -X POST http://127.0.0.1:8000/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Demo Pencil Case","description":"Demo pencil case","category":"stationery","price":6.49,"stock":10}'

# Create an order (total is computed server-side)
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_name":"Demo Customer","product_id":1,"quantity":2,"status":"pending"}'
```

## Verification

Every endpoint was tested live with curl on 30 Nov 2026 (see `TESTS.md`
for the full command-by-command log, including HTTP statuses). Highlights:

- `GET /health` → 200 `{"status":"ok","service":"demo-store-api"}`
- Products: list, search (`?search=mug` → only Demo Coffee Mug), combined
  filter (`category=electronics&min_price=15&in_stock=true` → 2 items),
  get-one, create (201), PUT, PATCH, delete (204, then 404 on re-fetch)
- Orders: list, create with server-computed total (2 × $4.99 = $9.98),
  get-one, filter by `status=paid`, PATCH status, delete (204, then 404)
- Validation: negative price rejected with **422**
- **Persistence:** an item created before a server restart was still
  returned by `GET /products/9` (200) after the restart
