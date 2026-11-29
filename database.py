import mysql.connector
from mysql.connector import pooling
from config import Config

connection_pool = None


def initialize_database_pool():
    global connection_pool

    connection_pool = pooling.MySQLConnectionPool(
        pool_name="nova_pool",
        pool_size=5,
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE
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