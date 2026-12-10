import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import main


class ShellAuthTests(unittest.TestCase):
    def test_startup_key_and_overrides(self):
        with patch('main.initialize_language'), patch('main.load_config', return_value=('https://example.test', 10, 0)), patch('main.Client') as client, patch('main.run', return_value=0), patch.dict('os.environ', {'PIAPAV_API_KEY': 'env-key'}), patch('builtins.input', side_effect=['list', 'get 1', '--jwt list', '--api-key override list', 'list', 'keys list', 'exit']):
            self.assertEqual(main.main(['--api-key', 'session-key']), 0)
            self.assertEqual([c.kwargs['api_key'] for c in client.call_args_list], ['session-key', 'session-key', None, 'override', 'session-key', 'session-key'])

    def test_startup_jwt(self):
        with patch('main.initialize_language'), patch('main.load_config', return_value=('https://example.test', 10, 0)), patch('main.Client') as client, patch('main.run', return_value=0), patch.dict('os.environ', {'PIAPAV_API_KEY': 'env-key'}), patch('builtins.input', side_effect=['list', '--api-key override list', 'list', 'exit']):
            self.assertEqual(main.main(['--jwt']), 0)
            self.assertEqual([c.kwargs['api_key'] for c in client.call_args_list], [None, 'override', None])

    def test_invalid_startup_key(self):
        with patch('main.initialize_language'), patch('main.run_shell') as shell:
            self.assertEqual(main.main(['--api-key', 'bad key']), 1)
            shell.assert_not_called()

    def test_direct_command(self):
        with patch('main.initialize_language'), patch('main.execute', return_value=0) as execute:
            self.assertEqual(main.main(['--api-key', 'key', 'list']), 0)
            execute.assert_called_once_with(['--api-key', 'key', 'list'])
