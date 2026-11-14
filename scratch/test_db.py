import asyncio
import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from app.models.database import User

load_dotenv()

async def test_db():
    db_url = os.getenv("DATABASE_URL")
    print(f"Testing database URL: {db_url}")
    try:
        engine = create_async_engine(db_url)
        async with engine.connect() as conn:
            print("Successfully connected to database!")
            # Check users
            result = await conn.execute(select(User).limit(5))
            users = result.all()
            print(f"Found {len(users)} users in database:")
            for u in users:
                print(f" - {u.email} (ID: {u.id}, Google ID: {u.google_id})")
        await engine.dispose()
    except Exception as e:
        print(f"Error connecting to database: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_db())
