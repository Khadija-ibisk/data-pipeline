"""
test_validation.py — Unit tests for SalesOrder Pydantic model.

Tests cover:
- Valid order creation
- Invalid quantity (zero and negative)
- Invalid price (zero and negative)
- Missing required fields
- Blank string fields
- Parametrized valid orders
"""

import pytest
from pydantic import ValidationError

from datapipeline.models import SalesOrder


# ── Helpers ───────────────────────────────────────────────────────────────────

def valid_data(**overrides) -> dict:
    base = {
        "order_id": 1,
        "customer_name": "Alice Martin",
        "country": "France",
        "product": "Laptop",
        "quantity": 2,
        "price": 1200.0,
    }
    base.update(overrides)
    return base


# ── Basic valid case ──────────────────────────────────────────────────────────

def test_valid_order_creates_successfully():
    order = SalesOrder(**valid_data())
    assert order.order_id == 1
    assert order.product == "Laptop"
    assert order.quantity == 2
    assert order.price == 1200.0


# ── Quantity validation ───────────────────────────────────────────────────────

def test_quantity_zero_raises_validation_error():
    with pytest.raises(ValidationError) as exc_info:
        SalesOrder(**valid_data(quantity=0))
    assert "quantity" in str(exc_info.value)


def test_quantity_negative_raises_validation_error():
    with pytest.raises(ValidationError):
        SalesOrder(**valid_data(quantity=-5))


# ── Price validation ──────────────────────────────────────────────────────────

def test_price_zero_raises_validation_error():
    with pytest.raises(ValidationError) as exc_info:
        SalesOrder(**valid_data(price=0.0))
    assert "price" in str(exc_info.value)


def test_price_negative_raises_validation_error():
    with pytest.raises(ValidationError):
        SalesOrder(**valid_data(price=-99.99))


# ── Missing fields ────────────────────────────────────────────────────────────

def test_missing_price_raises_validation_error():
    data = valid_data()
    del data["price"]
    with pytest.raises(ValidationError):
        SalesOrder(**data)


def test_missing_customer_name_raises_validation_error():
    data = valid_data()
    del data["customer_name"]
    with pytest.raises(ValidationError):
        SalesOrder(**data)


# ── Blank string fields ───────────────────────────────────────────────────────

def test_blank_product_raises_validation_error():
    with pytest.raises(ValidationError):
        SalesOrder(**valid_data(product="   "))


def test_blank_country_raises_validation_error():
    with pytest.raises(ValidationError):
        SalesOrder(**valid_data(country=""))


# ── Unknown fields forbidden ──────────────────────────────────────────────────

def test_extra_fields_are_forbidden():
    with pytest.raises(ValidationError):
        SalesOrder(**valid_data(discount=10))


# ── Parametrized valid cases ──────────────────────────────────────────────────

@pytest.mark.parametrize("qty,price", [
    (1, 0.01),
    (5, 250.50),
    (100, 9.99),
    (1000, 1.0),
])
def test_parametrized_valid_quantities_and_prices(qty, price):
    order = SalesOrder(**valid_data(quantity=qty, price=price))
    assert order.quantity == qty
    assert order.price == price


# ── model_dump returns correct keys ──────────────────────────────────────────

def test_model_dump_has_all_fields():
    order = SalesOrder(**valid_data())
    dumped = order.model_dump()
    expected_keys = {"order_id", "customer_name", "country", "product", "quantity", "price"}
    assert set(dumped.keys()) == expected_keys
