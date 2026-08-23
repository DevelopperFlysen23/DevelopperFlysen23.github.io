"""Seed helper for the storefront.

Loads products.json and prints the catalog that the FastAPI service
will expose. This script documents the canonical product data and can
be extended to load entries into a SQL database.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = BASE_DIR / "products.json"


def read_catalog() -> dict:
    with PRODUCTS_FILE.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def main() -> None:
    catalog = read_catalog()
    print(f"Loaded {len(catalog['products'])} products:")
    for product in catalog["products"]:
        print(
            f"  [{product['id']}] {product['name']} "
            f"({product['category']}) {product['price']} {product['currency']}"
        )


if __name__ == "__main__":
    main()
