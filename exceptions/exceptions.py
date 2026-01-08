class FilmNotFoundException(Exception):
    def __init__(self, message: str = "Фильм не найден"):
        super().__init__(message)


class EmptyHistoryException(Exception):
    def __init__(self, message: str = "История поиска пуста"):
        super().__init__(message)


class EmptyStatisticException(Exception):
    def __init__(self, message: str = "Нет статистики"):
        super().__init__(message)


class LinkNotFoundException(Exception):
    def __init__(self, message: str = "Ссылка не найдена"):
        super().__init__(message)
