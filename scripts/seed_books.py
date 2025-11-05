# scripts/seed_books.py
from pymongo import MongoClient
import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "bookstore")

client = MongoClient(MONGO_URI)
db = client[MONGO_DB]

books = [
    {"title": "1984", "author": "George Orwell", "genre": "Dystopian", "price": 9.99, "stock": 15},
    {"title": "The Alchemist", "author": "Paulo Coelho", "genre": "Adventure", "price": 12.5, "stock": 20},
    {"title": "Sapiens", "author": "Yuval Noah Harari", "genre": "History", "price": 15.0, "stock": 10},
    {"title": "The Pragmatic Programmer", "author": "Andrew Hunt", "genre": "Programming", "price": 35.0, "stock": 7}
]

db.books.delete_many({})  # clear
result = db.books.insert_many(books)
print("✅ Seeded sample books:", result.inserted_ids)