import aiosqlite

DB_PATH = "phone_numbers.db"


async def init_db() -> None:
    conn = await aiosqlite.connect(DB_PATH)
    await conn.execute(
        """
        CREATE TABLE IF NOT EXISTS phone_numbers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_transcript TEXT NOT NULL,
            parsed_number TEXT NOT NULL,
            language TEXT NOT NULL DEFAULT 'en',
            collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    await conn.commit()
    await conn.close()


async def get_connection() -> aiosqlite.Connection:
    conn = await aiosqlite.connect(DB_PATH)
    conn.row_factory = aiosqlite.Row
    return conn
