from bson import ObjectId
from backend.db_connections import mongo_db


def create_book(data):
    result = mongo_db.books.insert_one(data)
    return str(result.inserted_id)


def get_books():
    books = list(mongo_db.books.find())
    for b in books:
        b["_id"] = str(b["_id"])
    return books


def get_book(book_id):
    try:
        book = mongo_db.books.find_one({"_id": ObjectId(book_id)})
    except Exception:
        return None
    if book:
        book["_id"] = str(book["_id"])
    return book


def update_book(book_id, data):
    mongo_db.books.update_one({"_id": ObjectId(book_id)}, {"$set": data})
    book = mongo_db.books.find_one({"_id": ObjectId(book_id)})
    if book:
        book["_id"] = str(book["_id"])
    return book


def delete_book(book_id):
    mongo_db.books.delete_one({"_id": ObjectId(book_id)})
    return {"message": "Book deleted successfully"}


def create_order(data):
    mongo_db.orders.insert_one(data)


def create_customer(data):
    res = mongo_db.customers.insert_one(data)
    return str(res.inserted_id)


def get_customer(customer_id):
    try:
        c = mongo_db.customers.find_one({"_id": ObjectId(customer_id)})
    except Exception:
        return None
    if c:
        c["_id"] = str(c["_id"])
    return c