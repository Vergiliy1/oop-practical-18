"""HTTP-клієнт на стандартній бібліотеці Python."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class RemoteError(ValueError):
    """Помилка отримання або формату віддалених даних."""


class JsonHttpClient:
    def __init__(self, opener=None, timeout=15):
        self.opener = opener or urlopen
        self.timeout = timeout

    def get(self, url):
        request = Request(url, headers={'User-Agent': 'OOP-Practical/1.0',
                                        'Accept': 'application/json'})
        try:
            with self.opener(request, timeout=self.timeout) as response:
                return json.load(response)
        except HTTPError as exc:
            raise RemoteError(f'Сервіс повернув HTTP {exc.code}. Перевірте ID або спробуйте пізніше.') from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise RemoteError('Не вдалося з’єднатися із сервісом. Перевірте інтернет.') from exc
        except (json.JSONDecodeError, UnicodeError) as exc:
            raise RemoteError('Сервіс повернув неправильний JSON.') from exc
