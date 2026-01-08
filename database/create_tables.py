import aiosqlite


DB_PATH = "cinemaBotDB.db"


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            first_name TEXT,
            username TEXT
        )
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            film_title TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
        """)

        await db.commit()
