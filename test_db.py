print("NOVA AI TEST STARTED")

from database import initialize_database_pool, test_database

try:
    initialize_database_pool()
    test_database()

    print("NOVA AI DATABASE: SUCCESS")

except Exception as e:
    print("DATABASE ERROR:", e)

input("Press Enter to exit...")