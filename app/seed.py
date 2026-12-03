"""Seed the database with generic demo data for the Demo Store.

Run explicitly (``python -m app.seed``) or automatically on startup when
the products table is empty. All data is clearly labelled demo data —
no real customers, products, or prices.
"""

from sqlalchemy.orm import Session

from . import models

DEMO_PRODUCTS = [
    {"name": "Demo Notebook", "description": "A4 lined demo notebook, 100 pages.",
     "category": "stationery", "price": 4.99, "stock": 120},
    {"name": "Demo Coffee Mug", "description": "Ceramic demo mug, 350 ml.",
     "category": "kitchen", "price": 9.99, "stock": 45},
    {"name": "Demo Desk Lamp", "description": "LED demo desk lamp with adjustable arm.",
     "category": "home", "price": 24.99, "stock": 30},
    {"name": "Demo Backpack", "description": "20 L demo backpack, water resistant.",
     "category": "accessories", "price": 39.99, "stock": 25},
    {"name": "Demo Water Bottle", "description": "Stainless steel demo bottle, 750 ml.",
     "category": "kitchen", "price": 14.99, "stock": 80},
    {"name": "Demo Wireless Mouse", "description": "USB demo wireless mouse, 2.4 GHz.",
     "category": "electronics", "price": 19.99, "stock": 60},
    {"name": "Demo T-Shirt", "description": "Cotton demo T-shirt, unisex, size M.",
     "category": "clothing", "price": 12.99, "stock": 0},
    {"name": "Demo Headphones", "description": "Over-ear demo headphones, wired.",
     "category": "electronics", "price": 29.99, "stock": 15},
]

DEMO_ORDERS = [
    # (customer_name, product index in DEMO_PRODUCTS, quantity, status)
    ("Demo Customer A", 0, 2, "paid"),
    ("Demo Customer B", 5, 1, "pending"),
    ("Demo Customer C", 3, 1, "shipped"),
]


def seed(db: Session) -> dict:
    """Insert demo data only if the products table is empty."""
    if db.query(models.Product).count() > 0:
        return {"seeded": False, "reason": "products table already has data"}
    products = [models.Product(**item) for item in DEMO_PRODUCTS]
    db.add_all(products)
    db.commit()
    for p in products:
        db.refresh(p)
    for customer, idx, qty, status in DEMO_ORDERS:
        product = products[idx]
        db.add(models.Order(
            customer_name=customer, product_id=product.id,
            quantity=qty, status=status,
            total=round(product.price * qty, 2),
        ))
    db.commit()
    return {"seeded": True, "products": len(products), "orders": len(DEMO_ORDERS)}


if __name__ == "__main__":
    from .database import Base, SessionLocal, engine

    Base.metadata.create_all(bind=engine)
    print(seed(SessionLocal()))
