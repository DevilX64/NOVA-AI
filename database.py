
import os
import mysql.connector
from mysql.connector import pooling
from config import Config

connection_pool = None


def initialize_database_pool():
    global connection_pool

    connection_options = {
        "pool_name": "nova_pool",
        "pool_size": 5,
        "host": Config.MYSQL_HOST,
        "port": int(os.getenv("MYSQL_PORT", "4000")),
        "user": Config.MYSQL_USER,
        "password": Config.MYSQL_PASSWORD,
        "database": Config.MYSQL_DATABASE,
        "ssl_ca": os.getenv(
            "MYSQL_SSL_CA",
            "/etc/ssl/certs/ca-certificates.crt"
        ),
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
    }

    connection_pool = pooling.MySQLConnectionPool(
        **connection_options
    )

    print("NOVA AI: MySQL connection pool initialized!")


def get_db():
    if connection_pool is None:
        raise RuntimeError("Database pool not initialized")

    return connection_pool.get_connection()


def test_database():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT DATABASE()")
    result = cursor.fetchone()

    print("Connected database:", result[0])

    cursor.close()
    db.close()
