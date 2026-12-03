"""Demo Store API — FastAPI + SQLAlchemy + SQLite.

Auth-free REST API for a small store: products and orders with full CRUD,
search/filter query params, and a /health endpoint. All data is generic
demo data (see app/seed.py). Interactive docs at /docs (Swagger UI).
"""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, SessionLocal, engine, get_db
from .seed import seed

VALID_ORDER_STATUSES = {"pending", "paid", "shipped", "cancelled"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Demo Store API",
    description="Auth-free CRUD REST API for a small demo store (products and orders), "
                "built with FastAPI, SQLAlchemy and SQLite.",
    version="1.0.0",
    lifespan=lifespan,
)


# ---------- helpers ----------
def _product_or_404(db: Session, product_id: int) -> models.Product:
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def _order_or_404(db: Session, order_id: int) -> models.Order:
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


def _order_out(order: models.Order) -> schemas.OrderOut:
    return schemas.OrderOut(
        id=order.id, customer_name=order.customer_name,
        product_id=order.product_id, quantity=order.quantity,
        status=order.status, total=order.total,
        product_name=order.product.name if order.product else None,
    )


def _recompute_total(db: Session, order: models.Order) -> None:
    product = _product_or_404(db, order.product_id)
    order.total = round(product.price * order.quantity, 2)


# ---------- health / root ----------
@app.get("/health")
def health():
    return {"status": "ok", "service": "demo-store-api"}


@app.get("/")
def root():
    return {"message": "Demo Store API — see /docs for interactive API documentation",
            "health": "/health"}


# ---------- products ----------
@app.get("/products", response_model=list[schemas.ProductOut])
def list_products(
    search: str | None = Query(default=None, description="Match against name/description"),
    category: str | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    in_stock: bool | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(models.Product)
    if search:
        like = f"%{search}%"
        q = q.filter(
            (models.Product.name.ilike(like)) | (models.Product.description.ilike(like))
        )
    if category:
        q = q.filter(models.Product.category == category)
    if min_price is not None:
        q = q.filter(models.Product.price >= min_price)
    if max_price is not None:
        q = q.filter(models.Product.price <= max_price)
    if in_stock is True:
        q = q.filter(models.Product.stock > 0)
    elif in_stock is False:
        q = q.filter(models.Product.stock == 0)
    return q.offset(skip).limit(limit).all()


@app.get("/products/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    return _product_or_404(db, product_id)


@app.post("/products", response_model=schemas.ProductOut, status_code=201)
def create_product(payload: schemas.ProductCreate, db: Session = Depends(get_db)):
    product = models.Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@app.put("/products/{product_id}", response_model=schemas.ProductOut)
def update_product(product_id: int, payload: schemas.ProductUpdate,
                    db: Session = Depends(get_db)):
    product = _product_or_404(db, product_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


@app.patch("/products/{product_id}", response_model=schemas.ProductOut)
def patch_product(product_id: int, payload: schemas.ProductUpdate,
                  db: Session = Depends(get_db)):
    return update_product(product_id, payload, db)


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = _product_or_404(db, product_id)
    db.delete(product)
    db.commit()
    return None


# ---------- orders ----------
@app.get("/orders", response_model=list[schemas.OrderOut])
def list_orders(
    status: str | None = None,
    customer: str | None = Query(default=None, description="Substring match on customer name"),
    product_id: int | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(models.Order)
    if status:
        q = q.filter(models.Order.status == status)
    if customer:
        q = q.filter(models.Order.customer_name.ilike(f"%{customer}%"))
    if product_id is not None:
        q = q.filter(models.Order.product_id == product_id)
    return [_order_out(o) for o in q.offset(skip).limit(limit).all()]


@app.get("/orders/{order_id}", response_model=schemas.OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    return _order_out(_order_or_404(db, order_id))


@app.post("/orders", response_model=schemas.OrderOut, status_code=201)
def create_order(payload: schemas.OrderCreate, db: Session = Depends(get_db)):
    if payload.status not in VALID_ORDER_STATUSES:
        raise HTTPException(status_code=422, detail=f"status must be one of {sorted(VALID_ORDER_STATUSES)}")
    product = _product_or_404(db, payload.product_id)
    order = models.Order(**payload.model_dump())
    order.total = round(product.price * payload.quantity, 2)
    db.add(order)
    db.commit()
    db.refresh(order)
    return _order_out(order)


@app.put("/orders/{order_id}", response_model=schemas.OrderOut)
def update_order(order_id: int, payload: schemas.OrderUpdate,
                 db: Session = Depends(get_db)):
    order = _order_or_404(db, order_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        if field == "status" and value not in VALID_ORDER_STATUSES:
            raise HTTPException(status_code=422, detail=f"status must be one of {sorted(VALID_ORDER_STATUSES)}")
        setattr(order, field, value)
    _recompute_total(db, order)
    db.commit()
    db.refresh(order)
    return _order_out(order)


@app.patch("/orders/{order_id}", response_model=schemas.OrderOut)
def patch_order(order_id: int, payload: schemas.OrderUpdate,
                db: Session = Depends(get_db)):
    return update_order(order_id, payload, db)


@app.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: int, db: Session = Depends(get_db)):
    order = _order_or_404(db, order_id)
    db.delete(order)
    db.commit()
    return None
