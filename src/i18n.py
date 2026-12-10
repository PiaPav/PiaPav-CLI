import sys
import json
from config import SESSION

LANG = 'en'
PREFERENCE = SESSION.with_name('language.json')
RU = {
    'Invalid session token. Please log in again.': 'Недействительный токен сессии. Выполните вход заново.',
    'Invalid API key. Check whether it is correct, expired or revoked.': 'Недействительный API-ключ. Проверьте правильность ключа, срок действия и не был ли он отозван.',
    'Use only one authentication method: JWT or API key.': 'Используйте только один способ авторизации: JWT или API-ключ.',
    'API key not found. Check the key ID.': 'API-ключ не найден. Проверьте ID ключа.',
    'Project not found or access denied.': 'Проект не найден или нет прав доступа.',
    'Invalid login.': 'Неверный логин.',
    'Invalid password.': 'Неверный пароль.',
    'This login already exists.': 'Логин уже существует.',
    'Monthly token limit exceeded. Contact your administrator.': 'Исчерпан месячный лимит токенов. Обратитесь к администратору.',
    'Request limit exceeded. Retry later or contact your administrator if your token quota is exhausted.': 'Превышен лимит запросов или токенов. Повторите позже; если исчерпан лимит токенов, обратитесь к администратору.',
    'Invalid request parameters.': 'Некорректные параметры запроса.',
    'Required field.': 'Обязательное поле.',
    'Expected an integer.': 'Ожидается целое число.',
    'Expected a string.': 'Ожидается строка.',
    'Value is too short.': 'Слишком короткое значение.',
    'Value is too long.': 'Слишком длинное значение.',
    'Value is below the minimum.': 'Значение меньше минимального.',
    'Value exceeds the maximum.': 'Значение превышает максимум.',
    'Unexpected field.': 'Неожиданное поле.',
    'Invalid value.': 'Недопустимое значение.',
    'Parameter': 'Параметр',
    'Authentication failed. Check your credentials.': 'Ошибка авторизации. Проверьте учётные данные.',
    'Access denied.': 'Доступ запрещён.',
    'Requested resource not found.': 'Запрошенный ресурс не найден.',
    'Server error. Try again later.': 'Ошибка сервера. Повторите позже.',
    'Request failed.': 'Запрос не выполнен.',

    'Key name must contain 1 to 128 characters.': 'Имя ключа должно содержать от 1 до 128 символов.',
    'Expiry must be an integer from 1 to 365.': 'Срок действия должен быть целым числом от 1 до 365.',
    'API key for project commands or shell session (or PIAPAV_API_KEY)': 'API-ключ для команд проектов или сеанса оболочки (или PIAPAV_API_KEY)',
    'Use saved JWT instead of session or environment API key': 'Использовать сохранённый JWT вместо ключа сеанса или окружения',
    'Manage API keys (JWT required)': 'Управление API-ключами (требуется JWT)',
    'List API keys': 'Список API-ключей',
    'Create API key': 'Создать API-ключ',
    'Revoke API key': 'Отозвать API-ключ',
    'Key name': 'Имя ключа',
    'Validity in days (1–365)': 'Срок действия в днях (1–365)',
    'Key ID': 'ID ключа',
    'API key revoked.': 'API-ключ отозван.',
    '--api-key is only supported for list, get and analyze.': '--api-key поддерживается только командами list, get и analyze.',
    'Invalid API key format.': 'Недопустимый формат API-ключа.',

    'Server': 'Сервер',
    'Type help for commands; exit to quit.': 'Введите help для просмотра команд, exit для выхода.',
    'Interactive shell: help [command], clear/cls, exit/quit, version.': 'Интерактивная оболочка: help [команда], clear/cls, exit/quit, version.',

    'PiaPav architecture analysis client': 'PiaPav — клиент архитектурного анализа',
    'Register an account': 'Зарегистрировать аккаунт',
    'Log in and save JWT tokens': 'Войти и сохранить JWT-токены',
    'Refresh saved JWT tokens': 'Обновить сохранённые JWT-токены',
    'Remove local session for configured server': 'Удалить локальную сессию текущего сервера',
    'Check API availability': 'Проверить доступность API',
    'List your projects': 'Показать список ваших проектов',
    'Get project status and result': 'Получить статус и результат проекта',
    'Submit repository and wait for analysis': 'Отправить репозиторий и дождаться анализа',
    'Change interface language': 'Изменить язык интерфейса',
    'Name': 'Имя', 'Surname': 'Фамилия', 'Login': 'Логин',
    'Project ID': 'ID проекта', 'Project name': 'Название проекта',
    'Public GitHub repository URL': 'URL публичного GitHub-репозитория',
    'Git branch name': 'Название ветки Git',
    'Return immediately after submission': 'Вернуться сразу после отправки заявки',
    'Save response JSON to file': 'Сохранить ответ JSON в файл',
    'Interface language (en or ru)': 'Язык интерфейса (en или ru)',
    'Password: ': 'Пароль: ', 'Login successful.': 'Вход выполнен.',
    'Session refreshed.': 'Сессия обновлена.', 'Logged out locally.': 'Локальная сессия удалена.',
    'Waiting for analysis... (Ctrl+C stops polling, not analysis)': 'Ожидание анализа... (Ctrl+C прекращает опрос, но не анализ)',
    'Unknown project status: {status}': 'Неизвестный статус проекта: {status}',
    'Interrupted. Submitted analysis continues on the server.': 'Прервано. Отправленный анализ продолжается на сервере.',
    'Error: {error}': 'Ошибка: {error}', 'Please log in first.': 'Сначала выполните вход (login).',
    'Timeout and poll interval must be positive': 'Таймаут и интервал опроса должны быть положительными',
    'Language saved.': 'Язык сохранён.',
    'usage: ': 'использование: ', 'positional arguments': 'позиционные аргументы',
    'options': 'параметры', 'optional arguments': 'необязательные аргументы',
    'show this help message and exit': 'показать справку и выйти',
    "show program's version number and exit": 'показать версию программы и выйти',
    'the following arguments are required: %s': 'необходимые аргументы: %s',
    'unrecognized arguments: %s': 'неизвестные аргументы: %s',
    'argument %(argument_name)s: %(message)s': 'аргумент %(argument_name)s: %(message)s',
    'invalid choice: %(value)r (choose from %(choices)s)': 'недопустимое значение: %(value)r (выберите из %(choices)s)',
    'invalid %(type)s value: %(value)r': 'недопустимое значение типа %(type)s: %(value)r',
    'expected one argument': 'ожидается один аргумент',
    '%(prog)s: error: %(message)s\n': '%(prog)s: ошибка: %(message)s\n',
}


def tr(message):
    return RU.get(message, message) if LANG == 'ru' else message


def select_language(language):
    global LANG
    LANG = language


def save_language(language):
    PREFERENCE.parent.mkdir(parents=True, exist_ok=True)
    PREFERENCE.write_text(json.dumps({'language': language}), encoding='utf-8')
    select_language(language)


def initialize_language(override=None):
    if override:
        select_language(override)
        return
    try:
        language = json.loads(PREFERENCE.read_text(encoding='utf-8')).get('language')
    except (OSError, ValueError, AttributeError):
        language = None
    if language in ('en', 'ru'):
        select_language(language)
        return
    if not sys.stdin.isatty():
        return
    while True:
        try:
            print('Language / Язык [1: English, 2: Русский]: ', end='', file=sys.stderr, flush=True)
            choice = input().strip().lower()
        except EOFError:
            return
        if choice in ('1', 'en', '2', 'ru', ''):
            save_language('ru' if choice in ('2', 'ru') else 'en')
            return
        print('Choose 1 or 2 / Выберите 1 или 2.', file=sys.stderr)
