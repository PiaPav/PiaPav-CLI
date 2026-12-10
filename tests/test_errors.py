import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stderr
from io import StringIO
import httpx
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import i18n
import main
from client import Client, format_error


class ErrorTests(unittest.TestCase):
    def setUp(self):
        previous = i18n.LANG
        self.addCleanup(i18n.select_language, previous)
        i18n.select_language('ru')

    def test_documented_codes(self):
        for status, code, expected in [(401,'INVALID_API_KEY','Недействительный API-ключ'), (401,'INVALID_TOKEN','Недействительный токен'), (400,'AMBIGUOUS_AUTH','только один способ'), (404,'API_KEY_NOT_FOUND','API-ключ не найден'), (404,'PROJECT_NO_RIGHT_OR_NOT_FOUND','Проект не найден'), (401,'INVALID_LOGIN','Неверный логин'), (401,'INVALID_PASSWORD','Неверный пароль'), (409,'LOGIN_ALREADY_EXISTS','Логин уже существует')]:
            with self.subTest(code=code):
                self.assertIn(expected, format_error(httpx.Response(status,json={'type':code})))

    def test_validation(self):
        text = format_error(httpx.Response(422,json={'detail':[{'loc':['body','expires_in_days'],'type':'less_than_equal','input':'SECRET'}]}))
        self.assertIn('body.expires_in_days: Значение превышает максимум.',text)
        self.assertNotIn('SECRET',text)

    def test_quota(self):
        self.assertIn('Исчерпан месячный лимит токенов',format_error(httpx.Response(429,json={'message':'Monthly token limit exceeded'})))
        self.assertIn('Превышен лимит запросов или токенов',format_error(httpx.Response(429)))
        i18n.select_language('en')
        self.assertIn('Monthly token limit exceeded',format_error(httpx.Response(429,json={'detail':'token quota exhausted'})))

    def test_non_json(self):
        self.assertIn('Ошибка сервера',format_error(httpx.Response(502,text='<html>secret</html>')))
        self.assertNotIn('html',format_error(httpx.Response(502,text='<html>secret</html>')))

    def test_console_429(self):
        requests=[]
        def handler(request):
            requests.append(request)
            return httpx.Response(429,json={'message':'Monthly token limit exceeded'})
        client=Client('https://example.test',10,'key')
        client.http.close()
        client.http=httpx.Client(base_url=client.url,transport=httpx.MockTransport(handler))
        stderr=StringIO()
        with patch('main.Client',return_value=client),redirect_stderr(stderr):
            code=main.execute(['--lang','ru','--api-key','key','analyze','--name','x','--url','https://github.com/x/y','--branch','main'])
        self.assertEqual(code,1)
        self.assertEqual(len(requests),1)
        self.assertIn('Ошибка: HTTP 429: Исчерпан месячный лимит токенов',stderr.getvalue())

    def test_console_revoke_not_found(self):
        client=Client('https://example.test',10)
        client.http.close()
        client.http=httpx.Client(base_url=client.url,transport=httpx.MockTransport(lambda r:httpx.Response(404,json={'type':'API_KEY_NOT_FOUND'})))
        stderr=StringIO()
        with patch('main.Client',return_value=client),patch('client.load_session',return_value={'access_token':'jwt'}),redirect_stderr(stderr):
            code=main.execute(['--lang','en','keys','revoke','12'])
        self.assertEqual(code,1)
        self.assertIn('Error: HTTP 404: API key not found.',stderr.getvalue())
