from src.db.connection import get_connection


async def save_phone(raw_transcript: str, parsed_number: str, language: str) -> int:
    conn = await get_connection()
    try:
        cursor = await conn.execute(
            "INSERT INTO phone_numbers (raw_transcript, parsed_number, language) VALUES (?, ?, ?)",
            (raw_transcript, parsed_number, language),
        )
        await conn.commit()
        row_id = cursor.lastrowid
        return row_id if row_id is not None else 0
    finally:
        await conn.close()


async def list_phones() -> list[dict]:
    conn = await get_connection()
    try:
        async with conn.execute(
            "SELECT id, raw_transcript, parsed_number, language, collected_at FROM phone_numbers ORDER BY collected_at DESC"
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    finally:
        await conn.close()


async def delete_phone(phone_id: int) -> bool:
    conn = await get_connection()
    try:
        cursor = await conn.execute(
            "DELETE FROM phone_numbers WHERE id = ?", (phone_id,)
        )
        await conn.commit()
        return cursor.rowcount > 0
    finally:
        await conn.close()
