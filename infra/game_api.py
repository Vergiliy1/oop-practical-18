"""Дані Genshin із публічного репозиторію genshindev/api."""
from copy import deepcopy
import re
from .http_client import JsonHttpClient, RemoteError


class GameApi:
    INDEX_URL = 'https://api.github.com/repos/genshindev/api/contents/assets/data'
    DATA_URL = 'https://raw.githubusercontent.com/genshindev/api/mistress/assets/data'

    def __init__(self, http=None):
        self.http = http or JsonHttpClient()
        self._cache = {}

    def _get(self, url):
        if url not in self._cache:
            self._cache[url] = self.http.get(url)
        return deepcopy(self._cache[url])

    def _list(self, category):
        data = self._get(f'{self.INDEX_URL}/{category}?ref=mistress')
        if not isinstance(data, list) or any(not isinstance(x, dict) for x in data):
            raise RemoteError('Неправильний формат списку об’єктів.')
        names = [x.get('name') for x in data if x.get('type') == 'dir']
        if any(not isinstance(name, str) for name in names):
            raise RemoteError('Список містить неправильні ID.')
        return sorted(names)

    def _entity(self, category, slug):
        if not isinstance(slug, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
            raise ValueError('ID має містити малі латинські літери, цифри та дефіси.')
        data = self._get(f'{self.DATA_URL}/{category}/{slug}/en.json')
        if not isinstance(data, dict):
            raise RemoteError('Неправильний формат опису об’єкта.')
        return data

    def list_characters(self):
        return self._list('characters')

    def list_weapons(self):
        return self._list('weapons')

    def character(self, slug):
        return self._entity('characters', slug)

    def weapon(self, slug):
        return self._entity('weapons', slug)
