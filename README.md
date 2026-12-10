# PiaPav CLI

Windows CLI for PiaPav Gateway. Download piapav-windows.zip from Releases and unpack it. Edit config.toml beside piapav.exe to change the server URL (default http://127.0.0.1:8000).

```powershell
.\piapav.exe --help
.\piapav.exe register --name Test --surname User --login test_user
.\piapav.exe login --login test_user
.\piapav.exe analyze --name Click --url https://github.com/pallets/click --branch main --output result.json
.\piapav.exe list
.\piapav.exe get 1
.\piapav.exe health
.\piapav.exe logout
```

Passwords are prompted, not stored. Tokens are stored locally as JSON, scoped by server URL, not encrypted. Use HTTPS for remote servers. Ctrl+C stops polling without canceling server-side analysis. Use `analyze --no-wait` to submit without polling.

## Development (Windows)

```powershell
uv lock
uv sync
uv run python src/main.py --help
uv run pyinstaller --clean --onefile --name piapav src/main.py
Copy-Item config.toml dist/config.toml
.\dist\piapav.exe --help
```

Commit uv.lock before pushing a version tag (e.g. v0.4.2). The included workflow builds and publishes the Windows release.

## Language / Язык

On first interactive launch, choose `1` (English) or `2` (Русский). The choice is saved in `%LOCALAPPDATA%\PiaPav\language.json`. Non-interactive runs default to English if no preference exists.

При первом интерактивном запуске выберите `1` (English) или `2` (Русский). Выбор сохраняется для следующих запусков. Для смены языка используйте:

```powershell
.\piapav.exe language ru
.\piapav.exe language en
.\piapav.exe --lang ru --help
.\piapav.exe --lang en analyze --help
```

`language` saves a preference; `--lang` overrides it for one invocation. Command names, JSON keys, server responses and analysis text are unchanged.

Команда `language` сохраняет выбор, а `--lang` действует только на текущий запуск. Имена команд, ключи JSON, ответы сервера и текст архитектурного заключения не переводятся.

## Краткая инструкция на русском

Скачайте `piapav-windows.zip` из Releases и распакуйте. Адрес API задаётся в `config.toml` рядом с `piapav.exe` (по умолчанию `http://127.0.0.1:8000`).

Выполните `register` для регистрации, `login` для входа, `analyze` для отправки репозитория, `list` для списка проектов, `get` для результата, `refresh` для обновления токенов, `logout` для выхода и `health` для проверки API. Примеры команд приведены выше. `--help` выводит справку, в том числе для каждой команды. Анализ опрашивается каждую секунду по умолчанию; `--no-wait` отключает ожидание, `--output` сохраняет JSON. Ctrl+C прекращает опрос, но не отменяет анализ на сервере. Пароль не сохраняется; JWT хранятся локально без шифрования. Для удалённого API используйте HTTPS.

Для сборки используйте команды из раздела Development. Перед публикацией тега `v0.4.2` добавьте сгенерированный `uv.lock` в Git.

## Interactive shell / Интерактивная оболочка

Launch `piapav.exe` without arguments (or double-click it) to enter the `piapav>` shell. Existing commands work without the executable prefix. Use `help`, `help analyze`, `clear` / `cls`, `version`, `exit` / `quit`. Ctrl+C interrupts the current operation without closing the shell or canceling a submitted analysis. Quote arguments containing spaces. Windows backslashes are preserved.

Запустите `piapav.exe` без аргументов или двойным щелчком. В оболочке `piapav>` вводите обычные команды без префикса `piapav.exe`. Команды `help`, `help analyze`, `clear` / `cls`, `version`, `exit` / `quit` работают локально. Ctrl+C прерывает текущую операцию, но не закрывает оболочку и не отменяет отправленный анализ. Аргументы с пробелами заключайте в кавычки.

```text
piapav> language ru
piapav> help analyze
piapav> login --login test_user
piapav> get 1 --output "C:\Users\Public\result.json"
piapav> exit
```

## API keys / API-ключи

Log in with JWT to manage keys. Creation returns the full secret in JSON;
store it securely, since listing keys returns metadata only. Keys are not saved by the CLI.

```powershell
.\piapav.exe login --login test_user
.\piapav.exe keys create --name "CI/CD" --expires-in-days 90
.\piapav.exe keys list
.\piapav.exe keys revoke 12
```

For automation, inject `PIAPAV_API_KEY` from your CI secret store or set it in
PowerShell (replace the placeholder with your key):

```powershell
$env:PIAPAV_API_KEY = '<key>'
.\piapav.exe list
.\piapav.exe get 1
.\piapav.exe analyze --name Click --url https://github.com/pallets/click --branch main
.\piapav.exe --jwt list
Remove-Item Env:PIAPAV_API_KEY
```

Alternatively, `--api-key <key>` before the command overrides the environment.
To start an interactive shell with a key for the entire session:

```powershell
.\piapav.exe --api-key '<key>'
```

Then enter `list`, `get 1` or `analyze` normally. A per-command `--api-key`
overrides the session key; `--jwt` overrides it for one command. Starting with
`--jwt` disables the environment key for the session. The startup key is not
saved to disk. Key management still requires JWT.
Avoid this option in automation because command-line secrets may be visible in
history or process listings. Project requests use exactly one authentication
header. API-key failures do not trigger JWT refresh or fallback. Key management
always uses JWT, even if `PIAPAV_API_KEY` is set. `logout` clears only local JWT;
it does not revoke keys or unset environment variables. Use HTTPS.

Для управления ключами выполните `login`, затем `keys create`, `keys list` или
`keys revoke`. Секрет выводится при создании; сохраните его безопасно.
CLI не сохраняет API-ключи. Для `list`, `get`, `analyze` используется ключ из
`PIAPAV_API_KEY` либо глобального аргумента `--api-key` (он имеет приоритет).
`--jwt` принудительно выбирает сохранённый JWT. Управление ключами всегда
выполняется через JWT. При ошибке ключа перехода на JWT нет. `logout` не отзывает
ключи и не очищает переменную окружения. В интерактивной оболочке команды
работают без префикса исполняемого файла; `help keys create` выводит справку.

Для запуска оболочки с ключом на весь сеанс: `.\piapav.exe --api-key '<key>'`.
Внутри оболочки вводите `list`, `get 1`, `analyze` без повторного ввода ключа.
Явный `--api-key` переопределяет ключ сеанса для одной команды, а `--jwt`
выбирает JWT для одной команды. При запуске с `--jwt` ключ из окружения
игнорируется на весь сеанс. Ключ не сохраняется на диск; аргументы запуска
могут быть видны в истории команд и списке процессов.

### API errors / Ошибки API

Known API error codes are translated into the selected CLI language (`--lang en` or
`--lang ru`). Errors go to stderr with the HTTP status and exit code 1. HTTP 422
shows invalid field names without echoing their submitted values. HTTP 429 shows
a token-quota message when the server identifies token exhaustion; otherwise it
reports a generic request/quota limit. No automatic retry is performed for 429.

Известные ошибки API выводятся на выбранном языке в stderr с HTTP-кодом и кодом
завершения 1. Для HTTP 422 отображаются имена некорректных полей без переданных
значений. При HTTP 429 выводится сообщение об исчерпании токенов, если причина
распознаётся из ответа сервера; иначе выводится общее сообщение о лимите.
Автоматического повтора запроса при 429 нет.
