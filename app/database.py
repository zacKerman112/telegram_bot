import aiosqlite as sq

async def db_start():
    async with sq.connect('arkonix.db') as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT,
                name TEXT,
                contact TEXT,
                message TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def add_request(req_type, name, contact, message):
    async with sq.connect('arkonix.db') as db:
        await db.execute(
            "INSERT INTO requests (type, name, contact, message) VALUES (?, ?, ?, ?)",
            (req_type, name, contact, message)
        )
        await db.commit()