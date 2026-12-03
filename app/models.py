"""SQLAlchemy models: Product and Order for the Demo Store."""

from sqlalchemy import Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    description = Column(String, default="")
    category = Column(String, default="general", index=True)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)

    orders = relationship("Order", back_populates="product")


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String, nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    status = Column(String, default="pending", index=True)  # pending|paid|shipped|cancelled
    total = Column(Float, nullable=False, default=0.0)

    product = relationship("Product", back_populates="orders")
