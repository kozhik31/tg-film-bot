import aiosqlite
from exceptions.exceptions import EmptyHistoryException, EmptyStatisticException


async def select_search_history(user_id) -> list[tuple]:
    async with aiosqlite.connect('cinemaBotDB.db') as db:
        cursor = await db.execute(  # language=SQL
            '''
            select film_title
            from history
            where user_id = ?
            order by id desc
            limit 30
            ''',
            (user_id,)
        )

        result = await cursor.fetchall()
        if not result:
            raise EmptyHistoryException("История поиска пуста")

        return [tuple(row) for row in result]


async def select_statistic(user_id) -> list[tuple]:
    async with aiosqlite.connect('cinemaBotDB.db') as db:
        cursor = await db.execute(  # language=SQL
            '''
            select film_title, count(*) as cnt
            from history
            where user_id = ?
            group by film_title
            order by cnt desc
            limit 30
            ''',
            (user_id,)
        )

        result = await cursor.fetchall()
        if not result:
            raise EmptyStatisticException("Нет статистики")

        return [tuple(row) for row in result]


async def select_top_n_films(n) -> list[tuple]:
    async with aiosqlite.connect('cinemaBotDB.db') as db:
        cursor = await db.execute(  # language=SQL
            '''
            select film_title, count(*) as cnt
            from history
            group by film_title
            order by cnt desc
            limit ?
            ''',
            (n,)
        )

        result = await cursor.fetchall()
        if not result:
            raise EmptyHistoryException("Не достаточно запросов для составления топа")

        return [tuple(row) for row in result]
