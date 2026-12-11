"""Bilingual help content; argparse remains the source of argument syntax."""
import i18n

# Description, authentication, examples, notes (English / Russian).
DATA = {
 'register': ('Create an account. Password is requested interactively.', 'Создаёт аккаунт. Пароль запрашивается интерактивно.', 'none', ['register --name Ivan --surname Ivanov --login ivan'], 'Then use login to sign in.', 'Затем выполните login для входа.'),
 'login': ('Sign in and save JWT tokens locally for the configured server.', 'Выполняет вход и сохраняет JWT-токены локально для текущего сервера.', 'none', ['login --login ivan'], 'The password is requested interactively.', 'Пароль запрашивается интерактивно.'),
 'logout': ('Remove saved JWT tokens for this server.', 'Удаляет сохранённые JWT-токены текущего сервера.', 'local', ['logout'], 'Does not revoke API keys or clear the shell API key.', 'Не отзывает API-ключи и не удаляет ключ текущей оболочки.'),
 'refresh': ('Renew the saved JWT session.', 'Обновляет сохранённую JWT-сессию.', 'refresh', ['refresh'], 'Sign in again if the refresh token is invalid.', 'Если refresh-токен недействителен, выполните login.'),
 'language': ('Save the interface language.', 'Сохраняет язык интерфейса.', 'local', ['language ru', 'language en'], 'Use --lang for a single invocation.', 'Используйте --lang для отдельного запуска.'),
 'health': ('Check the configured API server.', 'Проверяет доступность настроенного API.', 'none', ['health'], 'Does not require an account.', 'Аккаунт не требуется.'),
 'list': ('Print the available projects as JSON.', 'Выводит доступные проекты в JSON.', 'project', ['list', '--api-key YOUR_KEY list'], 'Use get with a project ID to retrieve the full result.', 'Для полного результата используйте get с ID проекта.'),
 'get': ('Retrieve a project status and analysis result.', 'Получает статус проекта и результат анализа.', 'project', ['get 15', 'get 15 --output result.json'], 'The response is printed even when --output is specified.', 'Ответ выводится в консоль даже при указании --output.'),
 'analyze': ('Submit a GitHub repository for architecture analysis.', 'Отправляет GitHub-репозиторий на архитектурный анализ.', 'project', ['analyze --name Demo --url https://github.com/user/repo --branch main', 'analyze --name Demo --url https://github.com/user/repo --branch main --no-wait'], 'pending: in progress; completed: finished; failed: analysis failed.\n--no-wait returns after submission. Ctrl+C stops polling, not server analysis.\nRelated commands: list, get.', 'pending: выполняется; completed: завершён; failed: ошибка анализа.\n--no-wait возвращает ответ сразу после отправки. Ctrl+C прекращает опрос, но не анализ на сервере.\nСвязанные команды: list, get.'),
 'keys': ('Manage personal API keys.', 'Управление персональными API-ключами.', 'jwt', ['keys list', 'keys create --name CI --expires-in-days 90', 'keys revoke 12'], 'Use help keys create for details. JWT is required even in an API-key shell.', 'Подробности: help keys create. JWT требуется даже в оболочке с API-ключом.'),
 'keys list': ('List API keys and their metadata.', 'Выводит список API-ключей и их метаданные.', 'jwt', ['keys list'], 'Full key values are not returned.', 'Полные значения ключей не возвращаются.'),
 'keys create': ('Create a named API key with a limited lifetime.', 'Создаёт именованный API-ключ с ограниченным сроком действия.', 'jwt', ['keys create --name CI --expires-in-days 90'], 'Name: 1–128 characters; lifetime: 1–365 days. Save the key securely: its full value is returned at creation.', 'Имя: 1–128 символов; срок: 1–365 дней. Сохраните ключ безопасно: полное значение возвращается при создании.'),
 'keys revoke': ('Revoke an API key by ID.', 'Отзывает API-ключ по ID.', 'jwt', ['keys revoke 12'], 'Use keys list to find the ID. The revoked key can no longer authenticate.', 'ID можно узнать через keys list. Отозванный ключ больше не подходит для авторизации.'),
 'help': ('Show general or command-specific help.', 'Показывает общую справку или справку команды.', 'local', ['help', 'help analyze', 'help keys create'], 'Shell command only; outside the shell use --help.', 'Команда оболочки; вне оболочки используйте --help.'),
 'version': ('Display the CLI version.', 'Показывает версию CLI.', 'local', ['version'], 'Outside the shell use --version.', 'Вне оболочки используйте --version.'),
 'clear': ('Clear the console.', 'Очищает консоль.', 'local', ['clear', 'cls'], 'Shell command only.', 'Только в оболочке.'),
 'exit': ('Close the interactive shell.', 'Завершает интерактивную оболочку.', 'local', ['exit', 'quit'], 'Saved JWT tokens are preserved.', 'Сохранённые JWT-токены остаются.'),
}
AUTH = {'none': ('Not required', 'Не требуется'), 'local': ('Local operation', 'Локальная операция'), 'refresh': ('Saved refresh token', 'Сохранённый refresh-токен'), 'project': ('JWT or API key', 'JWT или API-ключ'), 'jwt': ('JWT only (login first)', 'Только JWT (сначала login)')}

def loc(en, ru):
    return ru if i18n.LANG == 'ru' else en

def title(name):
    return loc(*DATA[name][:2])

def details(name):
    en, ru, auth, examples, note_en, note_ru = DATA[name]
    return '\n'.join([loc('AUTHENTICATION:', 'АВТОРИЗАЦИЯ:'), '    '+loc(*AUTH[auth]), '', loc('EXAMPLES:', 'ПРИМЕРЫ:'), *('    '+x for x in examples), '', loc('NOTES:', 'ПРИМЕЧАНИЯ:'), *('    '+x for x in loc(note_en,note_ru).splitlines())])

def general(version):
    lines = [f'PiaPav CLI v{version}', loc('Software architecture analysis client', 'Клиент архитектурного анализа ПО'), '', loc('USAGE:', 'ИСПОЛЬЗОВАНИЕ:'), '    piapav [--lang {en,ru}] [--api-key KEY | --jwt] [COMMAND]', '']
    for heading, names in [(('ACCOUNT:', 'АККАУНТ:'), ('register','login','logout','refresh')), (('PROJECTS:', 'ПРОЕКТЫ:'), ('analyze','list','get')), (('API KEYS (JWT):', 'API-КЛЮЧИ (JWT):'), ('keys list','keys create','keys revoke')), (('SYSTEM:', 'СИСТЕМА:'), ('health','language')), (('INTERACTIVE SHELL:', 'ИНТЕРАКТИВНАЯ ОБОЛОЧКА:'), ('help','version','clear','exit'))]:
        lines += [loc(*heading), *(f'    {n:14} {title(n)}' for n in names), '']
    lines += [loc('GLOBAL OPTIONS:', 'ГЛОБАЛЬНЫЕ ПАРАМЕТРЫ:'), '    --api-key KEY  '+loc('API key for projects or shell session (PIAPAV_API_KEY)', 'API-ключ для проектов или сеанса (PIAPAV_API_KEY)'), '    --jwt          '+loc('Use saved JWT instead of session/environment key', 'Использовать JWT вместо ключа сеанса/окружения'), '    --lang en|ru   '+loc('Interface language', 'Язык интерфейса'), '    --version     '+loc('Show version', 'Показать версию'), '    -h, --help    '+loc('Show help', 'Показать справку'), '', loc('QUICK START:', 'БЫСТРЫЙ СТАРТ:'), '    piapav login --login username', '    piapav list', '    piapav --api-key YOUR_KEY', '', loc('DETAILED HELP:', 'ПОДРОБНАЯ СПРАВКА:'), '    piapav analyze --help', '    piapav keys create --help', '    help analyze  /  help keys create '+loc('(in shell)', '(в оболочке)'), '', 'API: https://api.piapav.ru '+loc('(default)', '(по умолчанию)')]
    return '\n'.join(lines)+'\n'

def shell_help(name):
    name = {'quit':'exit','cls':'clear'}.get(name,name)
    if name not in ('help','version','clear','exit'):
        return None
    return name.upper()+' — '+title(name)+'\n\n'+details(name)
