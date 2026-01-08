from aiohttp import ClientSession
from exceptions.exceptions import FilmNotFoundException

FILM_URL = "https://api.themoviedb.org/3/search/movie"


async def get_film(api_key, title, session: ClientSession):
    params = {
        "api_key": api_key,
        "language": "ru-RU",
        "include_adult": "True",
        "query": title
    }

    async with session.get(FILM_URL, params=params) as resp:
        resp.raise_for_status()
        films = await resp.json()

    if len(films['results']) == 0:
        raise FilmNotFoundException("Фильма с таким название не существует")

    film = films['results'][0]
    film_title = film['title']
    overview = film['overview']
    poster_path = film['poster_path']
    rating = film['vote_average']

    return film_title, overview, poster_path, rating
