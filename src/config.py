import json
import os
import sys
import tomllib
from pathlib import Path


FROZEN = getattr(sys, 'frozen', False)

ROOT = (
    Path(sys.executable).resolve().parent
    if FROZEN
    else Path(__file__).resolve().parents[1]
)

BUNDLE_ROOT = Path(getattr(sys, '_MEIPASS', ROOT))

SESSION = (
    Path(os.environ.get(
        'LOCALAPPDATA', Path.home() / '.local' / 'share'
    ))
    / 'PiaPav'
    / 'session.json'
)


def load_config():
    external_path = ROOT / 'config.toml'
    embedded_path = BUNDLE_ROOT / 'config.toml'

    if external_path.exists():
        path = external_path
    elif embedded_path.exists():
        path = embedded_path
    else:
        path = None

    data = (
        tomllib.loads(path.read_text(encoding='utf-8'))
        if path is not None
        else {}
    )

    server = data.get('server', {})
    analysis = data.get('analysis', {})

    url = server.get(
        'url', 'https://api.piapav.ru'
    ).rstrip('/')

    timeout = float(server.get('timeout', 120))
    interval = float(analysis.get('poll_interval', 1))

    if timeout <= 0 or interval <= 0:
        raise ValueError(
            'Timeout and poll interval must be positive'
        )

    return url, timeout, interval


def load_session(url):
    if not SESSION.exists():
        return {}

    data = json.loads(
        SESSION.read_text(encoding='utf-8')
    )

    return data.get(url, {})


def save_session(url, tokens):
    data = (
        json.loads(SESSION.read_text(encoding='utf-8'))
        if SESSION.exists()
        else {}
    )

    if tokens:
        data[url] = tokens
    else:
        data.pop(url, None)

    SESSION.parent.mkdir(parents=True, exist_ok=True)

    tmp = SESSION.with_suffix('.tmp')
    tmp.write_text(json.dumps(data), encoding='utf-8')
    tmp.replace(SESSION)