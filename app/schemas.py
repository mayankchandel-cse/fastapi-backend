"""Pydantic schemas: request validation and response shapes."""

from pydantic import BaseModel, Field


# --- Products ---
class ProductBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = ""
    category: str = "general"
    price: float = Field(ge=0)
    stock: int = Field(ge=0, default=0)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    """Full update (PUT): every field optional here so PUT and PATCH share
    one shape; PUT callers should send the complete object."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    category: str | None = None
    price: float | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)


class ProductOut(ProductBase):
    id: int

    model_config = {"from_attributes": True}


# --- Orders ---
class OrderBase(BaseModel):
    customer_name: str = Field(min_length=1, max_length=100)
    product_id: int
    quantity: int = Field(ge=1, default=1)
    status: str = "pending"


class OrderCreate(OrderBase):
    pass


class OrderUpdate(BaseModel):
    customer_name: str | None = Field(default=None, min_length=1, max_length=100)
    product_id: int | None = None
    quantity: int | None = Field(default=None, ge=1)
    status: str | None = None


class OrderOut(BaseModel):
    id: int
    customer_name: str
    product_id: int
    quantity: int
    status: str
    total: float
    product_name: str | None = None

    model_config = {"from_attributes": True}
