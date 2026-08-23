# shop-demo

A full storefront demo with a product catalog, shopping cart, checkout flow,
a collaborative recommendation service, and an isolated payments microservice.

## Architecture

The frontend (HTML/CSS/JS) communicates with two backend components:

- **Storefront API (Python / FastAPI)** — catalog, cart, and checkout.
- **Payments microservice (Go)** — validates and captures charges.
- **Recommender (Python / NumPy)** — item-item similarity suggestions.
- **Relational schema (SQL)** — PostgreSQL/SQLite data model.

```
shop-demo/
  index.html            frontend entry point
  css/  js/             frontend assets
  python/
    app.py              FastAPI storefront backend
    recommend.py        NumPy item-item recommender
    seed_products.py    catalog loader / seed helper
    products.json       sample product catalog
    interactions.csv     sample customer interaction data
    requirements.txt    python dependencies
  go/payments/
    main.go             payments microservice
  sql/
    schema.sql          database schema
  README.md
  LICENSE
```

## Storefront API

Run from the `python/` directory:

```
pip install -r requirements.txt
python app.py
```

Endpoints:

- `GET /products` — list the catalog (optional `?category=` filter).
- `GET /products/{id}` — fetch a single product.
- `POST /cart` — add an item. Body: `{ "product_id": 1, "quantity": 2 }`.
  Returns a `cart_id` and the cart contents.
- `POST /checkout` — convert a cart into an order. Body:
  `{ "cart_id": "<id>", "customer_id": 1, "payment_token": "tok_abc123" }`.
  Returns an order reference with a pending payment status.

The catalog is read from `products.json`. Cart and order state are kept
in memory and reset when the process restarts.

## Recommender

`recommend.py` builds an interaction matrix from `interactions.csv`, then
computes cosine similarity between products:

```
python recommend.py
```

The `recommend(product_id, top_n=3)` function returns the most similar
products, which the storefront can surface as "related items".

## Payments microservice

The Go service accepts charge requests and validates them without making
any external network call (the gateway is stubbed):

```
cd go/payments
go run .
curl -X POST http://localhost:8080/charge \
  -d '{"amount": 39.98, "currency": "USD", "token": "tok_abc12345"}'
```

Validation rules: positive amount, three-letter ISO currency, and a token
matching `tok_<alphanumeric>` format. Successful charges return a
transaction id and a `captured` status.

## SQL schema

`sql/schema.sql` defines `customers`, `products`, `orders`, and
`order_items`, with foreign keys and supporting indexes. It is compatible
with both PostgreSQL and SQLite.

## License

MIT — see LICENSE.
