import asyncio
import socket
from sqlalchemy.ext.asyncio import create_async_engine

async def check_postgres():
    # Check port 5432 first
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1.0)
    try:
        s.connect(('127.0.0.1', 5432))
        print("Port 5432 is open!")
        s.close()
    except Exception as e:
        print(f"Port 5432 is closed: {e}")
        return

    # Try connecting with sqlalchemy asyncpg
    url = "postgresql+asyncpg://reborn:reborn@localhost:5432/reborn_db"
    print(f"Trying to connect to {url}...")
    engine = create_async_engine(url)
    try:
        async with engine.connect() as conn:
            print("Successfully connected to PostgreSQL database!")
    except Exception as e:
        print(f"Failed to connect to PostgreSQL: {e}")

if __name__ == "__main__":
    asyncio.run(check_postgres())
