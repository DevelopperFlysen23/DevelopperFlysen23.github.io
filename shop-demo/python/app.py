"""FastAPI storefront backend.

Exposes a product catalog, a cart resource, and a checkout endpoint.
Catalog data is loaded from a local JSON file (products.json). Order
state is kept in an in-memory store for demonstration purposes.
"""

import json
import os
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = BASE_DIR / "products.json"


def load_products() -> List[dict]:
    with PRODUCTS_FILE.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return data["products"]


PRODUCTS = {p["id"]: p for p in load_products()}


@dataclass
class CartItem:
    product_id: int
    quantity: int


@dataclass
class Cart:
    items: Dict[int, CartItem] = field(default_factory=dict)


class CartRequest(BaseModel):
    product_id: int
    quantity: int = 1


class CheckoutRequest(BaseModel):
    cart_id: str
    customer_id: Optional[int] = None
    payment_token: str


class CheckoutResponse(BaseModel):
    order_id: str
    total: float
    currency: str
    status: str


app = FastAPI(title="shop-demo storefront", version="1.0.0")

carts: Dict[str, Cart] = {}
orders: Dict[str, dict] = {}


@app.get("/products")
def get_products(category: Optional[str] = None) -> List[dict]:
    """Return the full catalog, optionally filtered by category."""
    items = list(PRODUCTS.values())
    if category:
        items = [p for p in items if p.get("category") == category]
    return items


@app.get("/products/{product_id}")
def get_product(product_id: int) -> dict:
    """Return a single product by id."""
    product = PRODUCTS.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="product not found")
    return product


@app.post("/cart")
def add_to_cart(payload: CartRequest) -> dict:
    """Add a product to a cart, creating the cart if needed."""
    if payload.product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="product not found")
    if payload.quantity <= 0:
        raise HTTPException(status_code=400, detail="quantity must be positive")

    cart_id = str(uuid.uuid4())
    cart = carts.setdefault(cart_id, Cart())
    existing = cart.items.get(payload.product_id)
    if existing:
        existing.quantity += payload.quantity
    else:
        cart.items[payload.product_id] = CartItem(payload.product_id, payload.quantity)

    return {
        "cart_id": cart_id,
        "items": [
            {"product_id": i.product_id, "quantity": i.quantity}
            for i in cart.items.values()
        ],
    }


@app.post("/checkout", response_model=CheckoutResponse)
def checkout(payload: CheckoutRequest) -> CheckoutResponse:
    """Convert a cart into an order and prepare it for payment."""
    cart = carts.get(payload.cart_id)
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="cart is empty or missing")
    if not payload.payment_token:
        raise HTTPException(status_code=400, detail="payment_token is required")

    total = 0.0
    currency = "USD"
    for item in cart.items.values():
        product = PRODUCTS[item.product_id]
        total += product["price"] * item.quantity
        currency = product["currency"]

    order_id = str(uuid.uuid4())
    orders[order_id] = {
        "order_id": order_id,
        "cart_id": payload.cart_id,
        "customer_id": payload.customer_id,
        "total": round(total, 2),
        "currency": currency,
        "status": "pending_payment",
    }
    del carts[payload.cart_id]

    return CheckoutResponse(
        order_id=order_id,
        total=round(total, 2),
        currency=currency,
        status="pending_payment",
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
