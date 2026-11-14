import sqlite3

def inspect():
    conn = sqlite3.connect("reborn_dev.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    # Query alembic_version if it exists
    cursor.execute("SELECT * FROM alembic_version;")
    versions = cursor.fetchall()
    print("Alembic Versions in DB:", versions)
    
    conn.close()

if __name__ == "__main__":
    inspect()
