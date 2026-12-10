import httpx
from config import load_session, save_session
from i18n import tr


class ApiError(Exception):
    pass


class Client:
    def __init__(self, url, timeout, api_key=None):
        self.url = url
        self.api_key = api_key
        self.http = httpx.Client(base_url=url, timeout=timeout)

    def close(self):
        self.http.close()

    def refresh(self):
        token = load_session(self.url).get('refresh_token')
        if not token:
            raise ApiError(tr('Please log in first.'))
        data = self.request('POST', '/v1/auth/refresh', {'refresh_token': token})
        save_session(self.url, data)
        return data

    def request(self, method, path, data=None, auth=False, allow_api_key=False):
        headers = {}
        use_key = auth and allow_api_key and self.api_key is not None
        if use_key:
            headers['X-API-Key'] = self.api_key
        elif auth:
            token = load_session(self.url).get('access_token')
            if not token:
                raise ApiError(tr('Please log in first.'))
            headers['Authorization'] = f'Bearer {token}'
        response = self.http.request(method, path, json=data, headers=headers)
        if auth and not use_key and response.status_code == 401:
            token = self.refresh()['access_token']
            headers['Authorization'] = f'Bearer {token}'
            response = self.http.request(method, path, json=data, headers=headers)
        if not response.is_success:
            raise ApiError(f'HTTP {response.status_code}: {response.text}')
        if response.status_code == 204:
            return None
        return response.json()
