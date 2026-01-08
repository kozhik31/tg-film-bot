import asyncio
import os

import aiohttp
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command
from aiogram.types import BotCommand, BotCommandScopeDefault, Message, InlineKeyboardButton, InlineKeyboardMarkup
from aiohttp import ClientSession

from database.inserts import insert_user, insert_history
from database.selects import select_statistic, select_search_history, select_top_n_films
from database.create_tables import init_db
from tmdb import get_film
from exceptions.exceptions import FilmNotFoundException
from link_search import get_link

BOT_TOKEN = os.environ.get('BOT_TOKEN')
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY')
CX = os.environ.get('CX')
POSTERS_URL = 'https://image.tmdb.org/t/p/w500'

rt = Router()


async def set_bot_commands(bot: Bot):
    commands = [
        BotCommand(command="start", description="Запустить бота"),
        BotCommand(command="help", description="Показать справку"),
        BotCommand(command="history", description="Показать историю поиска"),
        BotCommand(command="stat", description="Показать статистику"),
        BotCommand(command="top", description="Показать топ фильмов")
    ]
    await bot.set_my_commands(commands, scope=BotCommandScopeDefault())


@rt.message(Command('start'))
async def send_welcome(message: Message):
    assert message.from_user is not None
    user_id = message.from_user.id
    first_name = message.from_user.first_name
    username = message.from_user.username

    await message.answer(f"Привет {first_name}!\nЯ filmBot\nНапиши название нужного фильма.")
    await insert_user(user_id, first_name, username)


@rt.message(Command('help'))
async def send_help_message(message: Message):
    assert message is not None
    await message.answer(
        "<b>Вот что я умею:</b>\n"
        "<code>/history</code> — история твоего поиска\n"
        "<code>/stat</code> — статистика твоих запросов\n"
        "<code>/top &lt;n&gt;</code> — топ n фильмов\n"
        "<i>&lt;film_name&gt;</i> — информация про фильм",
        parse_mode="HTML"
    )


@rt.message(Command('history'))
async def send_search_history(message: Message):
    assert message.from_user is not None

    user_id = message.from_user.id
    history = await select_search_history(user_id)
    films = [film[0] for film in history]
    text = f"Вот ваша история поиска:\n{'\n'.join(films)}"
    await message.answer(text)


@rt.message(Command('stat'))
async def send_user_stat(message: Message):
    assert message.from_user is not None

    user_id = message.from_user.id
    stats = await select_statistic(user_id)
    res = {stat[0]: stat[1] for stat in stats}
    text = f"Вот ваша статистика:\n{'\n'.join(f"{film}: {count}" for film, count in res.items())}"
    await message.answer(text)


@rt.message(Command('top'))
async def send_top_n_films(message: Message):
    assert message.text is not None

    args = message.text.split()
    if len(args) != 2:
        await message.answer("Использование: /top <число>")
        return
    try:
        n = int(args[1])
    except ValueError:
        await message.answer("n должно быть целым числом")
        return
    if n <= 0:
        await message.answer("n должно быть > 0")
        return

    top = await select_top_n_films(n)
    res = {t[0]: t[1] for t in top}
    text = f"Вот топ {n} популярных фильмов:\n{'\n'.join(f"{film}: {count}" for film, count in res.items())}"
    await message.answer(text)


async def _create_btn(link) -> InlineKeyboardMarkup:
    btn = InlineKeyboardButton(
        text="🎥 Смотреть фильм",
        url=link
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[[btn]])
    return kb


@rt.message(F.text & ~F.text.startswith("/"))
async def find_film(message: Message, tmdb_session: ClientSession):
    assert message.from_user is not None
    assert message.text is not None

    film_title = message.text.strip()
    try:
        title, description, poster, rating = await get_film(TMDB_API_KEY, film_title, tmdb_session)
    except FilmNotFoundException as ex:
        await message.answer(str(ex))
        return

    poster_url = f"{POSTERS_URL}{poster}"
    text = f"{title} {rating}\n{description}"

    link = await get_link(title, tmdb_session, GOOGLE_API_KEY, CX)
    btn = await _create_btn(link)

    await message.answer_photo(photo=poster_url, caption=text, reply_markup=btn)

    await insert_history(message.from_user.id, title)


async def main():
    if not BOT_TOKEN or not TMDB_API_KEY or not GOOGLE_API_KEY or not CX:
        raise RuntimeError("Какой то из ключей отсутствует")

    await init_db()

    bot = Bot(token=BOT_TOKEN)

    dp = Dispatcher()
    dp.include_router(rt)
    await set_bot_commands(bot)
    tmdb_session = aiohttp.ClientSession()

    print("я запустився!")

    try:
        await dp.start_polling(bot, tmdb_session=tmdb_session)
    finally:
        await tmdb_session.close()
        await bot.session.close()


if __name__ == '__main__':
    asyncio.run(main())
