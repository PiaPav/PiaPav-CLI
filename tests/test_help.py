import subprocess
import sys
import unittest
from pathlib import Path

MAIN = Path(__file__).resolve().parents[1] / 'src' / 'main.py'
COMMANDS = ['register','login','logout','refresh','language','health','list','get','analyze','keys','keys list','keys create','keys revoke']

class HelpTests(unittest.TestCase):
    def test_all_commands_bilingual(self):
        for lang, auth, examples in [('en','AUTHENTICATION:', 'EXAMPLES:'), ('ru','АВТОРИЗАЦИЯ:', 'ПРИМЕРЫ:')]:
            for command in COMMANDS:
                with self.subTest(lang=lang, command=command):
                    result = subprocess.run([sys.executable,str(MAIN),'--lang',lang,*command.split(),'--help'],capture_output=True,text=True,encoding='utf-8')
                    self.assertEqual(result.returncode,0,result.stderr)
                    self.assertIn(auth,result.stdout)
                    self.assertIn(examples,result.stdout)
    def test_shell_help(self):
        for lang, heading in [('en','EXAMPLES:'),('ru','ПРИМЕРЫ:')]:
            result = subprocess.run([sys.executable,str(MAIN),'--lang',lang],input='help\nhelp keys create\nhelp exit\nclear --help\nhelp version\nexit\n',capture_output=True,text=True,encoding='utf-8')
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(result.stdout.count(heading),4)
    def test_general(self):
        for lang, heading in [('en','QUICK START:'),('ru','БЫСТРЫЙ СТАРТ:')]:
            result = subprocess.run([sys.executable,str(MAIN),'--lang',lang,'--help'],capture_output=True,text=True,encoding='utf-8')
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn(heading,result.stdout)
            self.assertIn('PIAPAV_API_KEY',result.stdout)
