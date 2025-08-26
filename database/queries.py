from database.db import get_pool

# Получение всех тэгов админов
async def get_admin_tags() -> list[str]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT admin_tag FROM admins;")
        return [r['admin_tag'] for r in rows]

# Добавление нового тега админа
async def add_admin_tag(admin_tag: str):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO admins (admin_tag) VALUES ($1) ON CONFLICT DO NOTHING;",
            admin_tag
        )

# Получение словаря каналов
async def get_channels_dict() -> dict[str, str]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT channel_name, channel_username FROM channels;")
        return {r['channel_name']: r['channel_username'] for r in rows}

# Добавление нового канала
async def add_channel(channel_username: str, channel_name: str):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO channels (channel_name, channel_username) VALUES ($1, $2) ON CONFLICT DO NOTHING;",
            channel_name, channel_username
        )

# Удаление канала по username
async def delete_channel(channel_username: str):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "DELETE FROM channels WHERE channel_username = $1;",
            channel_username
        )

