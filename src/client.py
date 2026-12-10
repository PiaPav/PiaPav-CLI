import httpx
from config import load_session, save_session
from i18n import tr


class ApiError(Exception):
    pass


ERROR_MESSAGES = {
    'INVALID_TOKEN': 'Invalid session token. Please log in again.',
    'INVALID_API_KEY': 'Invalid API key. Check whether it is correct, expired or revoked.',
    'AMBIGUOUS_AUTH': 'Use only one authentication method: JWT or API key.',
    'API_KEY_NOT_FOUND': 'API key not found. Check the key ID.',
    'PROJECT_NO_RIGHT_OR_NOT_FOUND': 'Project not found or access denied.',
    'INVALID_LOGIN': 'Invalid login.',
    'INVALID_PASSWORD': 'Invalid password.',
    'LOGIN_ALREADY_EXISTS': 'This login already exists.',
}


def clean_text(value):
    # Avoid terminal control sequences and unbounded server output.
    return ''.join(c if c.isprintable() else ' ' for c in value)[:500].strip()


def format_error(response):
    status = response.status_code
    try:
        body = response.json()
    except ValueError:
        body = None
    if not isinstance(body, dict):
        body = {}
    code = body.get('type')
    message = body.get('message')
    detail = body.get('detail')
    if status == 429:
        # The API does not document a quota-specific error code.
        evidence = ' '.join(v for v in (code, message, detail) if isinstance(v, str)).lower().replace('_', ' ')
        quota = ('token' in evidence and any(w in evidence for w in ('limit', 'quota', 'exhaust', 'insufficient'))) or ('токен' in evidence and any(w in evidence for w in ('лимит', 'исчерпан', 'недостаточно')))
        text = tr('Monthly token limit exceeded. Contact your administrator.') if quota else tr('Request limit exceeded. Retry later or contact your administrator if your token quota is exhausted.')
    elif isinstance(code, str) and code in ERROR_MESSAGES:
        text = tr(ERROR_MESSAGES[code])
    elif status == 422:
        text = tr('Invalid request parameters.')
        if isinstance(detail, list):
            lines = []
            for item in detail[:10]:
                if not isinstance(item, dict):
                    continue
                loc = item.get('loc', [])
                field = '.'.join(str(v) for v in loc if isinstance(v, (str, int))) if isinstance(loc, list) else ''
                kind = item.get('type')
                explanations = {
                    'missing': 'Required field.', 'int_parsing': 'Expected an integer.',
                    'int_type': 'Expected an integer.', 'string_type': 'Expected a string.',
                    'string_too_short': 'Value is too short.', 'string_too_long': 'Value is too long.',
                    'greater_than_equal': 'Value is below the minimum.', 'less_than_equal': 'Value exceeds the maximum.',
                    'extra_forbidden': 'Unexpected field.',
                }
                explanation = explanations.get(kind) if isinstance(kind, str) else None
                lines.append(f'{clean_text(field) or tr("Parameter")}: {tr(explanation or "Invalid value.")}')
            if lines:
                text += '\n  ' + '\n  '.join(lines)
    elif status == 401:
        text = tr('Authentication failed. Check your credentials.')
    elif status == 403:
        text = tr('Access denied.')
    elif status == 404:
        text = tr('Requested resource not found.')
    elif status >= 500:
        text = tr('Server error. Try again later.')
    else:
        text = tr('Request failed.')
    # Unknown structured errors may contain useful server-provided context.
    # Never echo validation input, raw HTML, arbitrary details or credentials.
    if status not in (401, 422) and not (status == 429 and quota) and not (isinstance(code, str) and code in ERROR_MESSAGES):
        extra = message if isinstance(message, str) else detail if isinstance(detail, str) else ''
        if extra:
            text += ' ' + clean_text(extra)
    return f'HTTP {status}: {text}'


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
            raise ApiError(format_error(response))
        if response.status_code == 204:
            return None
        return response.json()
