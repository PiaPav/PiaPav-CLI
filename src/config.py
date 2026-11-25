import json
import os
import sys
import tomllib
from pathlib import Path

ROOT = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parents[1]
SESSION = Path(os.environ.get('LOCALAPPDATA', Path.home() / '.local' / 'share')) / 'PiaPav' / 'session.json'


def load_config():
    path = ROOT / 'config.toml'
    data = tomllib.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    server, analysis = data.get('server', {}), data.get('analysis', {})
    url = server.get('url', 'http://127.0.0.1:8000').rstrip('/')
    timeout, interval = float(server.get('timeout', 120)), float(analysis.get('poll_interval', 1))
    if timeout <= 0 or interval <= 0:
        raise ValueError('Timeout and poll interval must be positive')
    return url, timeout, interval


def load_session(url):
    if not SESSION.exists():
        return {}
    data = json.loads(SESSION.read_text(encoding='utf-8'))
    return data.get(url, {})


def save_session(url, tokens):
    data = json.loads(SESSION.read_text(encoding='utf-8')) if SESSION.exists() else {}
    if tokens:
        data[url] = tokens
    else:
        data.pop(url, None)
    SESSION.parent.mkdir(parents=True, exist_ok=True)
    tmp = SESSION.with_suffix('.tmp')
    tmp.write_text(json.dumps(data), encoding='utf-8')
    tmp.replace(SESSION)
