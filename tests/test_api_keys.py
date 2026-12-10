import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import httpx
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from client import Client, ApiError
import main

class ApiKeyTests(unittest.TestCase):
    def setUp(self):
        self.requests = []
        self.responses = []
        self.client = Client('https://example.test', 10, 'test-key')
        self.client.http.close()
        def handler(request):
            self.requests.append(request)
            status, body = self.responses.pop(0)
            return httpx.Response(status, json=body) if status != 204 else httpx.Response(204)
        self.client.http = httpx.Client(base_url=self.client.url, transport=httpx.MockTransport(handler))
        self.addCleanup(self.client.close)
        self.session = patch('client.load_session', return_value={'access_token':'jwt','refresh_token':'refresh'})
        self.session.start(); self.addCleanup(self.session.stop)

    def run_command(self, *args):
        return main.run(main.parser().parse_args(args), self.client, 0)

    def test_project_list_and_get(self):
        self.responses = [(200, {'total':0,'data':[]}), (200, {'id':1})]
        self.run_command('list'); self.run_command('get','1')
        for r in self.requests:
            self.assertEqual(r.headers['X-API-Key'], 'test-key')
            self.assertNotIn('Authorization', r.headers)

    def test_analysis_poll(self):
        self.responses = [(202, {'id':1,'status':'pending'}), (200, {'id':1,'status':'completed'})]
        self.assertEqual(self.run_command('analyze','--name','x','--url','https://github.com/x/y','--branch','main'),0)
        self.assertEqual([r.method for r in self.requests], ['POST','GET'])
        for r in self.requests:
            self.assertEqual(r.headers['X-API-Key'],'test-key')
            self.assertNotIn('Authorization',r.headers)

    def test_invalid_key_no_refresh(self):
        self.responses = [(401, {'type':'INVALID_API_KEY'})]
        with self.assertRaises(ApiError): self.run_command('list')
        self.assertEqual(len(self.requests),1)

    def test_key_management_jwt_and_empty_delete(self):
        import json
        self.responses = [(200, {'total':0,'items':[]}), (201, {'key':'new-key'}), (204,None)]
        self.run_command('keys','list')
        self.run_command('keys','create','--name','CI','--expires-in-days','90')
        self.run_command('keys','revoke','12')
        self.assertEqual([(r.method,r.url.path) for r in self.requests], [('GET','/v1/api-keys'),('POST','/v1/api-keys'),('DELETE','/v1/api-keys/12')])
        self.assertEqual(json.loads(self.requests[1].content),{'name':'CI','expires_in_days':90})
        for r in self.requests:
            self.assertEqual(r.headers['Authorization'],'Bearer jwt')
            self.assertNotIn('X-API-Key',r.headers)

    def test_jwt_refresh_preserved(self):
        self.client.api_key = None
        self.responses = [(401,{}),(200,{'access_token':'new','refresh_token':'new-refresh'}),(200,{})]
        with patch('client.save_session') as save:
            self.run_command('list')
            save.assert_called_once()
        self.assertEqual(self.requests[1].url.path,'/v1/auth/refresh')
        self.assertEqual(self.requests[2].headers['Authorization'],'Bearer new')

    def test_expiry_validation(self):
        for value in ('0','366','abc'):
            with self.assertRaises(SystemExit):
                main.parser().parse_args(['keys','create','--name','CI','--expires-in-days',value])

    def test_auth_selection(self):
        with patch.dict('os.environ',{'PIAPAV_API_KEY':'env-key'}), patch('main.Client') as client, patch('main.run',return_value=0):
            for args, expected in [(['list'],'env-key'),(['--api-key','explicit','list'],'explicit'),(['--jwt','list'],None)]:
                self.assertEqual(main.execute(args),0)
                self.assertEqual(client.call_args.kwargs['api_key'],expected)

if __name__ == '__main__': unittest.main()
