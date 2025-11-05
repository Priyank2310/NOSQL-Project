import uuid
from datetime import datetime
from backend.db_connections import cassandra_session


def log_transaction(book_id, user_id, quantity, action):
    tx_id = str(uuid.uuid4())
    cassandra_session.execute("""
        INSERT INTO transactions (book_id, transaction_id, event_time, user_id, quantity, action)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (book_id, tx_id, datetime.utcnow(), user_id, quantity, action))
    return tx_id