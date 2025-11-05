# backend/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict, List
from pathlib import Path
import importlib.util
import datetime
from bson import ObjectId
from fastapi.responses import JSONResponse

app = FastAPI(title="Bookstore Inventory API", version="1.3")

# ----------------------------------------------------------
# Utility: Dynamic module loader
# ----------------------------------------------------------
def load_module_from_path(name: str, relpath: str):
    base = Path(__file__).parent
    path = base / relpath
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Load backend modules dynamically
mongo_ops = load_module_from_path("mongo_ops", "models/mongo_ops.py")
redis_ops = load_module_from_path("redis_ops", "models/redis_ops.py")
cassandra_ops = load_module_from_path("cassandra_ops", "models/cassandra_ops.py")

# ----------------------------------------------------------
# Helper: Clean MongoDB documents (ObjectId, datetime, etc.)
# ----------------------------------------------------------
def clean_doc(doc):
    """Recursively convert ObjectId and datetime objects to serializable strings."""
    if isinstance(doc, list):
        return [clean_doc(d) for d in doc]
    if isinstance(doc, dict):
        result = {}
        for k, v in doc.items():
            if isinstance(v, ObjectId):
                result[k] = str(v)
            elif isinstance(v, datetime.datetime):
                result[k] = v.isoformat()
            elif isinstance(v, (list, dict)):
                result[k] = clean_doc(v)
            else:
                result[k] = v
        return result
    return doc


# ----------------------------------------------------------
# Schemas
# ----------------------------------------------------------
class Product(BaseModel):
    name: str = Field(..., example="The Pragmatic Programmer")
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    category: Optional[str] = None
    attributes: Optional[Dict[str, str]] = {}
    stock: int = Field(0, ge=0)


class Order(BaseModel):
    book_id: str
    user_id: str
    quantity: int = Field(..., ge=1)


class Customer(BaseModel):
    name: str
    email: str
    preferences: Optional[Dict[str, str]] = {}

# ----------------------------------------------------------
# Health Endpoint
# ----------------------------------------------------------
@app.get("/health")
def health():
    return {"status": "ok"}

# ----------------------------------------------------------
# PRODUCTS
# ----------------------------------------------------------
@app.post("/products", status_code=201)
def create_product(product: Product):
    """Create a new product and store in Mongo + Redis."""
    try:
        data = product.dict()
        inserted_id = mongo_ops.create_book(data)

        # Cache in Redis
        redis_ops.cache_stock(str(inserted_id), data.get("stock", 0))
        redis_ops.cache_book(str(inserted_id), data, ttl=600)

        data["_id"] = str(inserted_id)
        return JSONResponse(content=clean_doc(data))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating product: {e}")


@app.get("/products")
def list_products():
    """Get all products."""
    try:
        books = mongo_ops.get_books()
        for b in books:
            s = redis_ops.get_cached_stock(str(b["_id"]))
            b["stock"] = s if s is not None else b.get("stock", 0)
        return JSONResponse(content=clean_doc(books))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing products: {e}")


@app.get("/products/{book_id}")
def get_product(book_id: str):
    """Get a single product by ID."""
    try:
        cached = redis_ops.get_cached_book(book_id)
        if cached:
            s = redis_ops.get_cached_stock(book_id)
            cached["stock"] = s if s is not None else cached.get("stock", 0)
            return JSONResponse(content=clean_doc(cached))

        book = mongo_ops.get_book(book_id)
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")

        redis_ops.cache_book(book_id, book, ttl=300)
        redis_ops.cache_stock(book_id, book.get("stock", 0))
        return JSONResponse(content=clean_doc(book))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving product: {e}")


@app.put("/products/{book_id}")
def update_product(book_id: str, product: Product):
    """Update a product."""
    try:
        updated = mongo_ops.update_book(book_id, product.dict())
        redis_ops.cache_book(book_id, product.dict(), ttl=300)
        redis_ops.cache_stock(book_id, product.stock)
        return JSONResponse(content=clean_doc(updated))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating product: {e}")


@app.delete("/products/{book_id}")
def delete_product(book_id: str):
    """Delete a product."""
    try:
        redis_ops.cache_stock(book_id, 0)
        result = mongo_ops.delete_book(book_id)
        return JSONResponse(content=clean_doc(result))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting product: {e}")

# ----------------------------------------------------------
# ORDERS
# ----------------------------------------------------------
@app.post("/orders")
def place_order(order: Order):
    """Place an order, update stock, log transaction."""
    try:
        # 1️⃣ Get stock (prefer Redis)
        stock = redis_ops.get_cached_stock(order.book_id)

        if stock is None:
            book = mongo_ops.get_book(order.book_id)
            if not book:
                raise HTTPException(status_code=404, detail="Book not found")
            stock = book.get("stock", 0)
            redis_ops.cache_stock(order.book_id, stock)

        # 2️⃣ Validate stock
        if stock < order.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock ({stock} available)")

        new_stock = stock - order.quantity

        # 3️⃣ Update Redis stock
        redis_ops.cache_stock(order.book_id, new_stock)
        redis_ops.increment_sales(order.book_id, order.quantity)

        # 4️⃣ Log in Cassandra (safe)
        tx_id = None
        try:
            tx_id = cassandra_ops.log_transaction(order.book_id, order.user_id, order.quantity, "purchase")
        except Exception as ce:
            print(f"⚠️ Cassandra log failed: {ce}")

        # 5️⃣ Save order in Mongo
        order_doc = {
            "book_id": order.book_id,
            "user_id": order.user_id,
            "quantity": order.quantity,
            "timestamp": datetime.datetime.utcnow(),
        }
        mongo_ops.create_order(order_doc)

        return JSONResponse(
            content=clean_doc({
                "message": "Order placed successfully",
                "transaction_id": tx_id or "not_logged",
                "remaining_stock": new_stock,
            })
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error placing order: {e}")

# ----------------------------------------------------------
# CUSTOMERS
# ----------------------------------------------------------
@app.post("/customers", status_code=201)
def create_customer(customer: Customer):
    try:
        cid = mongo_ops.create_customer(customer.dict())
        return JSONResponse(content=clean_doc({"_id": str(cid), **customer.dict()}))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating customer: {e}")


@app.get("/customers/{customer_id}")
def get_customer(customer_id: str):
    try:
        customer = mongo_ops.get_customer(customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return JSONResponse(content=clean_doc(customer))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving customer: {e}")

# ----------------------------------------------------------
# SEARCH
# ----------------------------------------------------------
@app.get("/search")
def search(q: str):
    """Search books by name, title, or author."""
    try:
        ql = q.lower()
        books = mongo_ops.get_books()
        result = [
            b for b in books
            if ql in (b.get("name", "").lower() or b.get("title", "").lower())
            or ql in b.get("author", "").lower()
        ]
        for b in result:
            b["stock"] = redis_ops.get_cached_stock(str(b["_id"])) or b.get("stock", 0)
        return JSONResponse(content=clean_doc(result))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching: {e}")

# ----------------------------------------------------------
# RECOMMENDATIONS
# ----------------------------------------------------------
@app.get("/recommendations/{customer_id}")
def recommend(customer_id: str, limit: int = 5):
    """Recommend books based on user preferences."""
    try:
        customer = mongo_ops.get_customer(customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")

        prefs = customer.get("preferences", {})
        books = mongo_ops.get_books()
        recs = []

        preferred_genre = prefs.get("genre")
        preferred_author = prefs.get("author")

        if preferred_genre:
            recs.extend([b for b in books if b.get("category") == preferred_genre or b.get("genre") == preferred_genre])
        if preferred_author:
            recs.extend([b for b in books if b.get("author") == preferred_author])

        seen = set()
        final = []
        for r in recs:
            if r["_id"] not in seen:
                seen.add(r["_id"])
                r["stock"] = redis_ops.get_cached_stock(str(r["_id"])) or r.get("stock", 0)
                final.append(r)
                if len(final) >= limit:
                    break

        # Fallback: top sellers
        if len(final) < limit:
            top = redis_ops.get_top_sellers(limit)
            for book_id, score in top:
                if book_id not in seen:
                    b = mongo_ops.get_book(book_id)
                    if b:
                        b["score"] = score
                        b["stock"] = redis_ops.get_cached_stock(book_id) or b.get("stock", 0)
                        final.append(b)
                        seen.add(book_id)
                        if len(final) >= limit:
                            break
        return JSONResponse(content=clean_doc(final[:limit]))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {e}")

# ----------------------------------------------------------
# TOP SELLERS
# ----------------------------------------------------------
@app.get("/top-sellers")
def top_sellers(limit: int = 5):
    """Get top-selling books from Redis."""
    try:
        top = redis_ops.get_top_sellers(limit)
        result = []
        for book_id, score in top:
            book = mongo_ops.get_book(book_id)
            if book:
                book["score"] = score
                book["stock"] = redis_ops.get_cached_stock(book_id) or book.get("stock", 0)
                result.append(book)
        return JSONResponse(content=clean_doc(result))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching top sellers: {e}")