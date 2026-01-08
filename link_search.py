import asyncio

import aiohttp
from aiohttp import ClientSession
from exceptions.exceptions import LinkNotFoundException

SEARCH_URL = 'https://www.googleapis.com/customsearch/v1'


async def _is_link_alive(url: str, session) -> bool:
    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
    }
    try:
        async with session.get(
                url,
                timeout=aiohttp.ClientTimeout(total=5),
                allow_redirects=True,
                headers=HEADERS,
        ) as resp:
            print(resp.status)
            return resp.status < 400 or resp.status == 403
    except (
            aiohttp.ClientError,
            asyncio.TimeoutError,
    ):
        return False


async def get_link(title, session: ClientSession, API_KEY, CX) -> str:
    req = f"{title} смотреть онлайн бесплатно"
    params = {
        "key": API_KEY,
        "cx": CX,
        "q": req,
        "num": 5
    }

    async with session.get(SEARCH_URL, params=params) as resp:
        resp.raise_for_status()
        result = await resp.json()

    links = [item["link"] for item in result.get("items", [])]

    for link in links:
        if await _is_link_alive(link, session):
            return link

    raise LinkNotFoundException("Ссылка не найдена")
