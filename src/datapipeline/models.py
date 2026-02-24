"""
models.py — Pydantic data models for schema validation.
SalesOrder is the canonical representation of a single sales record.
"""

from pydantic import BaseModel, Field, field_validator, model_validator


class SalesOrder(BaseModel):
    """
    Represents a validated sales order.

    All fields are required. Types are strictly enforced.
    quantity and price must be strictly positive.
    """

    order_id: int = Field(..., description="Unique order identifier")
    customer_name: str = Field(..., min_length=1, description="Customer full name")
    country: str = Field(..., min_length=1, description="Customer country")
    product: str = Field(..., min_length=1, description="Product name")
    quantity: int = Field(..., description="Number of units ordered")
    price: float = Field(..., description="Unit price in USD")

    # ── Validators ────────────────────────────────────────────────────────────

    @field_validator("quantity")
    @classmethod
    def quantity_must_be_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError(f"quantity must be > 0, got {v}")
        return v

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError(f"price must be > 0, got {v}")
        return v

    @field_validator("customer_name", "country", "product", mode="before")
    @classmethod
    def strip_and_check_not_blank(cls, v: str) -> str:
        if isinstance(v, str):
            v = v.strip()
            if not v:
                raise ValueError("Field cannot be blank")
        return v

    # ── Config ────────────────────────────────────────────────────────────────

    model_config = {
        "extra": "forbid",          # Reject unknown fields
        "str_strip_whitespace": True,
    }
