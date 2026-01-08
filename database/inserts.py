import aiosqlite


async def insert_user(id, first_name, username):
    async with aiosqlite.connect('cinemaBotDB.db') as db:
        await db.execute(  # language=SQL
            '''
            insert
            or ignore into users
                (user_id, first_name, username)
            values (?, ?, ?)
            ''',
            (id, first_name, username)
        )
        await db.commit()


async def insert_history(user_id, film_title):
    async with aiosqlite.connect('cinemaBotDB.db') as db:
        await db.execute(  # language=SQL
            '''
            insert into history
                (user_id, film_title)
            values (?, ?)
            ''',
            (user_id, film_title)
        )
        await db.commit()
