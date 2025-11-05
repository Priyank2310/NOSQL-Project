# 📚 Bookstore Inventory Management System

**Python · FastAPI · MongoDB · Redis · Cassandra**

A scalable and efficient backend system built using **FastAPI**, showcasing how multiple databases can be integrated seamlessly to manage a bookstore’s complete inventory, orders, and customer information. The project leverages each database for its unique strengths, ensuring high performance, consistency, and scalability.

---

## 🚀 Overview

The **Bookstore Inventory Management System** provides a backend solution for modern bookstores, combining the power of **NoSQL databases** with the simplicity of Python and FastAPI.
It manages product catalogs, order histories, and customer information efficiently while ensuring real-time stock synchronization and fault-tolerant operations.

---

## 🎯 Problem Statement

Traditional bookstore systems relying on a single database face challenges such as:

* Difficulty handling both structured and semi-structured data
* Slow response times for frequent inventory updates
* Limited scalability for high-traffic or large datasets

To solve these issues, this system uses a **multi-database architecture**, where each database performs a specialized role:

| Database      | Role                                                            |
| ------------- | --------------------------------------------------------------- |
| **MongoDB**   | Stores books, customers, and order details                      |
| **Redis**     | Provides caching, stock synchronization, and top-seller ranking |
| **Cassandra** | Logs and scales order transactions for analytics                |

---

## 🧠 System Design

### ⚙️ Architecture Overview

**Backend (FastAPI):** Core RESTful API that manages books, customers, orders, and search functionalities.
**Databases:** Integrated MongoDB, Redis, and Cassandra each serving specialized use cases.
**Service Layer:** Encapsulates data operations for maintainability and performance.

---

### 🧩 Data Flow

1️⃣ The client (frontend or API consumer) sends a request to FastAPI.
2️⃣ FastAPI processes the request and routes it to the appropriate service.
3️⃣ The service interacts with MongoDB, Redis, or Cassandra depending on the use case.
4️⃣ The processed result is returned as a clean, optimized JSON response.

---

## 🗂️ Project Structure

```
📦 Bookstore-Inventory-Management-System
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── models/
│   │   ├── mongo_ops.py        # MongoDB CRUD operations
│   │   ├── redis_ops.py        # Redis caching operations
│   │   └── cassandra_ops.py    # Cassandra logging and analytics
│   ├── scripts/
│   │   ├── seed_data.py        # Initial data seeding
│   │   └── db_setup.py         # DB setup utilities
│   ├── Dockerfile              # Docker configuration for backend
│   └── requirements.txt        # Python dependencies
│
├── .env                        # Environment variables (not pushed to Git)
├── .gitignore                  # Ignored files and folders
└── README.md                   # Project documentation
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/Priyank2310/NOSQL-Project.git
cd NOSQL-Project
```

### 2️⃣ Create a Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3️⃣ Install Dependencies

```bash
pip install -r backend/requirements.txt
```

If missing:

```bash
pip install fastapi uvicorn pymongo redis cassandra-driver python-dotenv requests
```

### 4️⃣ Configure Databases (.env File)

```
MONGO_URI=mongodb://localhost:27017/
REDIS_URL=redis://localhost:6379/
CASSANDRA_HOST=127.0.0.1
```

### 5️⃣ Run Databases via Docker

```bash
docker run -d -p 27017:27017 mongo
docker run -d -p 6379:6379 redis
docker run -d -p 9042:9042 cassandra
```

### 6️⃣ Run the Backend Server

```bash
cd backend
uvicorn main:app --reload
```

Visit API Docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 📡 API Endpoints

| Method   | Endpoint                         | Description            |
| -------- | -------------------------------- | ---------------------- |
| `GET`    | `/health`                        | API health check       |
| `POST`   | `/products`                      | Add a new book         |
| `GET`    | `/products`                      | View all books         |
| `GET`    | `/products/{book_id}`            | Fetch book details     |
| `PUT`    | `/products/{book_id}`            | Update book details    |
| `DELETE` | `/products/{book_id}`            | Delete a book          |
| `POST`   | `/orders`                        | Place an order         |
| `POST`   | `/customers`                     | Add a new customer     |
| `GET`    | `/customers/{customer_id}`       | Fetch customer info    |
| `GET`    | `/search?q=`                     | Search books           |
| `GET`    | `/recommendations/{customer_id}` | Recommend books        |
| `GET`    | `/top-sellers`                   | View top-selling books |

---

## 🧮 Database Responsibilities

### 🟢 MongoDB

* Stores product, customer, and order details
* Supports flexible and schema-less data models

### 🔴 Redis

* Provides caching for frequently accessed book data
* Maintains real-time stock and sales leaderboard

### 🔶 Cassandra

* Stores distributed order logs and historical analytics
* Ensures data durability and high write throughput

---

## 🧾 Example API Calls

### Add a Book

```bash
POST /products
{
  "name": "The Pragmatic Programmer",
  "description": "Classic software development guide",
  "price": 599,
  "category": "Programming",
  "stock": 25
}
```

### Place an Order

```bash
POST /orders
{
  "book_id": "672f1234abcde",
  "user_id": "CUST001",
  "quantity": 3
}
```

---

## 🧠 Key Features

✅ Multi-database integration for optimized data handling
✅ Real-time caching and stock management
✅ Scalable transaction storage and analytics
✅ Clean and modular FastAPI architecture
✅ Error-handled, production-ready REST API

---

## 🚀 Future Enhancements

* 🔐 Add authentication and authorization (JWT)
* 📊 Build analytics dashboard for sales metrics
* ☁️ Docker Compose setup for seamless deployment
* 📦 Implement message queues for async order processing

---

## 🏁 Conclusion

The **Bookstore Inventory Management System** demonstrates an effective backend solution integrating **MongoDB**, **Redis**, and **Cassandra** with **FastAPI**. By combining these technologies, the system achieves:

* ⚡ High-speed data access and caching
* 💾 Reliable and flexible data persistence
* 📈 Scalable analytics and reporting capabilities

This architecture can serve as a strong foundation for enterprise-level inventory and order management applications.

---

## 👨‍💻 Author

**Priyank Aniket Maheshwari**
🎓 NGD Project | Roll No. 52 | Section A
📧 [[priyankmaheshwari23@gmail.com](mailto:your.email@example.com)]
💻 Built with ❤️ using Python & FastAPI

---

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-brightgreen?logo=fastapi)
![MongoDB](https://img.shields.io/badge/MongoDB-Database-green?logo=mongodb)
![Redis](https://img.shields.io/badge/Redis-Cache-red?logo=redis)
![Cassandra](https://img.shields.io/badge/Cassandra-Analytics-blueviolet?logo=apache-cassandra)
![License](https://img.shields.io/badge/License-MIT-yellow)