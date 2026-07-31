from fastapi import FastAPI, Header, HTTPException

from database.product_repository import get_all_products
from database.settings_repository import get_or_create_api_key, get_setting


app = FastAPI(
    title="SmartShelf Public API",
    description=(
        "Read-only product availability feed. "
        "Intended for trusted partner apps (e.g. shopping assistants) "
        "to check what a store currently has in stock."
    ),
    version="1.0.0"
)


def _check_api_key(x_api_key: str | None):

    valid_key = get_or_create_api_key()

    if not x_api_key or x_api_key != valid_key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key.")


@app.get("/")
def health_check():
    return {
        "status": "ok",
        "service": "SmartShelf Public API",
        "docs": "/docs"
    }


@app.get("/products")
def list_products(x_api_key: str | None = Header(default=None)):
    """
    Returns currently available products: name, price, stock quantity,
    unit, and category. Requires a valid X-API-Key header.
    """

    _check_api_key(x_api_key)

    store_name = get_setting("store_name") or "My Store"
    currency_symbol = get_setting("currency_symbol") or "₹"

    products = get_all_products(active_only=True)

    return {
        "store_name": store_name,
        "currency": currency_symbol,
        "products": [
            {
                "name": p["name"],
                "price": p["selling_price"],
                "stock": p["quantity"],
                "unit": p["unit"],
                "category": p["category"],
                "in_stock": p["quantity"] > 0
            }
            for p in products
        ]
    }


@app.get("/products/{product_name}")
def check_product(product_name: str, x_api_key: str | None = Header(default=None)):
    """
    Checks availability of a single product by (case-insensitive)
    exact name match. Requires a valid X-API-Key header.
    """

    _check_api_key(x_api_key)

    products = get_all_products(active_only=True)

    match = next(
        (p for p in products if p["name"].strip().lower() == product_name.strip().lower()),
        None
    )

    if match is None:
        raise HTTPException(status_code=404, detail="Product not found.")

    return {
        "name": match["name"],
        "price": match["selling_price"],
        "stock": match["quantity"],
        "unit": match["unit"],
        "category": match["category"],
        "in_stock": match["quantity"] > 0
    }
