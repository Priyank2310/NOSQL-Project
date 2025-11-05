import os
from pymongo import MongoClient, errors as pymongo_errors
import redis
from cassandra.cluster import Cluster

# -------- MongoDB --------
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "bookstore")


def connect_mongo():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print(f"✅ Connected to MongoDB at {MONGO_URI}")
        return client[MONGO_DB]
    except pymongo_errors.ServerSelectionTimeoutError as e:
        raise RuntimeError(f"❌ Cannot connect to MongoDB: {e}")


mongo_db = connect_mongo()

# -------- Redis --------
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))


def connect_redis():
    try:
        r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
        r.ping()
        print(f"✅ Connected to Redis at {REDIS_HOST}:{REDIS_PORT}")
        return r
    except redis.exceptions.RedisError as e:
        raise RuntimeError(f"❌ Cannot connect to Redis: {e}")


redis_client = connect_redis()

# -------- Cassandra --------
CASSANDRA_HOSTS = os.getenv("CASSANDRA_HOSTS", "127.0.0.1").split(",")
CASSANDRA_KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "bookstore_ks")


def connect_cassandra():
    try:
        cluster = Cluster(CASSANDRA_HOSTS)
        session = cluster.connect()
        session.execute(f"""
            CREATE KEYSPACE IF NOT EXISTS {CASSANDRA_KEYSPACE}
            WITH replication = {{ 'class': 'SimpleStrategy', 'replication_factor': 1 }};
        """)
        session.set_keyspace(CASSANDRA_KEYSPACE)
        session.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                book_id text,
                transaction_id text,
                event_time timestamp,
                user_id text,
                quantity int,
                action text,
                PRIMARY KEY ((book_id), event_time, transaction_id)
            ) WITH CLUSTERING ORDER BY (event_time DESC);
        """)
        print(f"✅ Connected to Cassandra ({CASSANDRA_HOSTS}) using keyspace '{CASSANDRA_KEYSPACE}'")
        return session
    except Exception as e:
        raise RuntimeError(f"❌ Cannot connect to Cassandra: {e}")


cassandra_session = connect_cassandra()