import pytest
from cinema_bot import _create_btn, send_top_n_films, find_film, send_search_history, send_user_stat


class FakeFromUser:
    def __init__(self, user_id=1, first_name="Test", username="@test"):
        self.id = user_id
        self.first_name = first_name
        self.username = username


class FakeMessage:
    def __init__(self, text, user_id=1):
        self.text = text
        self.from_user = FakeFromUser(user_id)

        self.last_answer = None
        self.photo_sent = False
        self.last_caption = None

    async def answer(self, text, **kwargs):
        self.last_answer = text

    async def answer_photo(self, photo, caption, reply_markup=None):
        self.photo_sent = True
        self.last_caption = caption


@pytest.mark.asyncio
async def test_created_button():
    link = 'example.com'
    btn = await _create_btn(link)

    assert btn.inline_keyboard[0][0].text == '🎥 Смотреть фильм'
    assert btn.inline_keyboard[0][0].url == link


@pytest.mark.asyncio
async def test_top_n_ok(monkeypatch: pytest.MonkeyPatch):
    async def fake_select_top_n(n):
        assert n == 2
        return [("Matrix", 5), ("Inception", 3)]

    monkeypatch.setattr('cinema_bot.select_top_n_films', fake_select_top_n)

    message = FakeMessage("/top 2")

    await send_top_n_films(message)

    assert "Matrix" in message.last_answer
    assert "Inception" in message.last_answer


@pytest.mark.asyncio
async def test_find_film_ok(monkeypatch: pytest.MonkeyPatch):
    async def fake_get_film(TMDB_API_KEY, title, session):
        return title, 'description', 'poster', 'rating'

    async def fake_get_link(title, tmdb_session, GOOGLE_API_KEY, CX):
        return 'example.com'

    async def fake_insert_history(id, title):
        pass

    monkeypatch.setattr('cinema_bot.get_film', fake_get_film)
    monkeypatch.setattr("cinema_bot.get_link", fake_get_link)
    monkeypatch.setattr("cinema_bot.insert_history", fake_insert_history)

    message = FakeMessage("тестик")

    await find_film(message, tmdb_session=None)

    assert message.photo_sent
    assert message.last_caption == 'тестик rating\ndescription'


@pytest.mark.asyncio
async def test_history_search(monkeypatch: pytest.MonkeyPatch):
    async def fake_select_search_history(id):
        assert id == 1
        return [("Matrix",), ("Inception",)]

    monkeypatch.setattr('cinema_bot.select_search_history', fake_select_search_history)

    message = FakeMessage("/history")

    await send_search_history(message)

    assert "Matrix" in message.last_answer
    assert "Inception" in message.last_answer


@pytest.mark.asyncio
async def test_user_stat(monkeypatch: pytest.MonkeyPatch):
    async def fake_select_statistic(id):
        assert id == 1
        return [("Matrix", 10), ("Inception", 5)]

    monkeypatch.setattr('cinema_bot.select_statistic', fake_select_statistic)

    message = FakeMessage("/stat")

    await send_user_stat(message)

    assert "Matrix: 10" in message.last_answer
    assert "Inception: 5" in message.last_answer
