import asyncpg
from config import DATABASE_URL

pool: asyncpg.Pool = None

async def connect_db():
    global pool
    pool = await asyncpg.create_pool(dsn=DATABASE_URL)

async def close_db():
    await pool.close()

async def get_pool():
    return pool
