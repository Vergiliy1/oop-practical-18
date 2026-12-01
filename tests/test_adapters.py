"""Ізоляція інфраструктури: моки, стаби та фейкове сховище."""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock, patch

from data.repository import Repository
from infra.console import ConsoleIO
from infra.display import ConsoleDisplayer, FileDisplayer, MemoryDisplayer
from infra.json_storage import JsonStorage
from infra.logger import Logger, ConsoleLogger, MemoryLogger
from presentation.dto import TextDTO


class FakeStorage:
    """Реалізація IStateStorage в пам'яті замість диска."""
    def __init__(self):
        self.data = {'schema_version': 1, 'states': {}}
    def read(self):
        return deepcopy(self.data)
    def write(self, value):
        self.data = deepcopy(value)


class RepositoryTests(unittest.TestCase):
    def test_fake_storage_save_load_names_and_isolation(self):
        storage = FakeStorage()
        repository = Repository(storage)
        original = {'items': [1]}
        repository.save('chars', 'B', original)
        repository.save('chars', 'A', {})
        repository.save('text', 'B', {'other': 2})
        original['items'].append(2)
        loaded = repository.load('chars', 'B')
        loaded['items'].append(3)
        self.assertEqual(repository.load('chars', 'B'), {'items': [1]})
        self.assertEqual(repository.names('chars'), ('A', 'B'))
        self.assertEqual(repository.load('text', 'B'), {'other': 2})
        self.assertEqual(repository.load_latest('chars'), ('A', {}))
        self.assertEqual(repository.load_latest('text'), ('B', {'other': 2}))

    def test_mock_storage_write_contract(self):
        # Arrange: read.return_value acts as a configurable stub.
        storage = Mock(spec=['read', 'write'])
        storage.read.return_value = {'schema_version': 1, 'states': {}}
        repository = Repository(storage)
        # Act
        repository.save('chars', 'Battle', {'turn': 1})
        # Assert: mock records the exact call and its arguments.
        storage.read.assert_called_once_with()
        storage.write.assert_called_once_with({
            'schema_version': 1,
            'states': {'chars': {'Battle': {'turn': 1}}},
            'last_saved': {'chars': 'Battle'},
        })


class AdapterTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'nested' / 'state.json'


    def test_failed_atomic_replace_keeps_old_file_and_cleans_temporary(self):
        storage = JsonStorage(self.path)
        storage.write({'old': 1})
        with patch('infra.json_storage.os.replace', side_effect=OSError('Denied')) as replace:
            with self.assertRaises(OSError):
                storage.write({'new': 2})
        replace.assert_called_once()
        self.assertEqual(storage.read(), {'old': 1})
        self.assertEqual(list(self.path.parent.glob('.state-*')), [])


if __name__ == '__main__':
    unittest.main()
