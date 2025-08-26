from database.db import get_pool
from datetime import datetime, timedelta
import pytz

# Московский часовой пояс
moscow_tz = pytz.timezone("Europe/Moscow")

def now_moscow():
    return datetime.now(moscow_tz)

async def add_or_update_user(user_id: int, username: str):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO users (user_id, username, is_alive, last_interaction)
            VALUES ($1, $2, TRUE, $3)
            ON CONFLICT (user_id) DO UPDATE SET
                is_alive = TRUE,
                username = $2,
                last_interaction = $3;
        """, user_id, username, now_moscow())

async def mark_user_dead(user_id: int):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            UPDATE users SET is_alive = FALSE WHERE user_id = $1;
        """, user_id)


async def get_statistics():
    pool = await get_pool()
    async with pool.acquire() as conn:
        total = await conn.fetchval("SELECT COUNT(*) FROM users;")
        alive = await conn.fetchval("SELECT COUNT(*) FROM users WHERE is_alive = TRUE;")
        dead = total - alive

        now = now_moscow()

        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago = now - timedelta(days=7)
        month_ago = now - timedelta(days=30)

        today = await conn.fetchval("SELECT COUNT(*) FROM users WHERE last_interaction >= $1;", today_start)
        week = await conn.fetchval("SELECT COUNT(*) FROM users WHERE last_interaction >= $1;", week_ago)
        month = await conn.fetchval("SELECT COUNT(*) FROM users WHERE last_interaction >= $1;", month_ago)

        return {
            "total": total,
            "alive": alive,
            "dead": dead,
            "today": today,
            "week": week,
            "month": month,
        }

async def get_all_user_ids():
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT user_id FROM users WHERE is_alive = TRUE")
        return [row["user_id"] for row in rows]
