import argparse
import getpass
import json
import os
import sys
import time
from pathlib import Path

import httpx
import i18n
import help_text
from shell import run_shell
from client import Client, ApiError
from config import load_config, save_session
from i18n import tr, initialize_language, save_language

argparse._ = tr

VERSION = '0.4.6'

def configure_console():
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')

configure_console()


def key_name(value):
    if not 1 <= len(value) <= 128:
        raise argparse.ArgumentTypeError(tr('Key name must contain 1 to 128 characters.'))
    return value


def expiry_days(value):
    try:
        days = int(value)
    except ValueError:
        days = 0
    if not 1 <= days <= 365:
        raise argparse.ArgumentTypeError(tr('Expiry must be an integer from 1 to 365.'))
    return days


class HelpParser(argparse.ArgumentParser):
    def format_help(self):
        if self.prog == 'piapav':
            return help_text.general(VERSION)
        return super().format_help()


def parser():
    p = HelpParser(prog='piapav', description=tr('PiaPav architecture analysis client'),
                                epilog=tr('Interactive shell: help [command], clear/cls, exit/quit, version.'))
    p.add_argument('--version', action='version', version=VERSION)
    p.add_argument('--lang', choices=('en', 'ru'), help=tr('Interface language (en or ru)'))
    auth = p.add_mutually_exclusive_group()
    auth.add_argument('--api-key', help=tr('API key for project commands or shell session (or PIAPAV_API_KEY)'))
    auth.add_argument('--jwt', action='store_true', help=tr('Use saved JWT instead of session or environment API key'))
    sub = p.add_subparsers(dest='command', required=True)
    def command(name, description):
        return sub.add_parser(name, help=tr(description), description=help_text.title(name), epilog=help_text.details(name), formatter_class=argparse.RawDescriptionHelpFormatter)
    r = command('register', 'Register an account')
    for name in ('name', 'surname', 'login'):
        r.add_argument('--' + name, required=True, help=tr(name.capitalize()))
    command('login', 'Log in and save JWT tokens').add_argument('--login', required=True, help=tr('Login'))
    command('language', 'Change interface language').add_argument('language', choices=('en', 'ru'), help=tr('Interface language (en or ru)'))
    command('refresh', 'Refresh saved JWT tokens')
    command('logout', 'Remove local session for configured server')
    command('health', 'Check API availability')
    command('list', 'List your projects')
    g = command('get', 'Get project status and result')
    g.add_argument('project_id', type=int, help=tr('Project ID'))
    g.add_argument('--output', type=Path, help=tr('Save response JSON to file'))
    a = command('analyze', 'Submit repository and wait for analysis')
    a.add_argument('--name', required=True, help=tr('Project name'))
    a.add_argument('--url', required=True, help=tr('Public GitHub repository URL'))
    a.add_argument('--branch', required=True, help=tr('Git branch name'))
    a.add_argument('--no-wait', action='store_true', help=tr('Return immediately after submission'))
    a.add_argument('--output', type=Path, help=tr('Save response JSON to file'))
    keys = command('keys', 'Manage API keys (JWT required)')
    key_sub = keys.add_subparsers(dest='key_command', required=True)
    key_sub.add_parser('list', help=tr('List API keys'), description=help_text.title('keys list'), epilog=help_text.details('keys list'), formatter_class=argparse.RawDescriptionHelpFormatter)
    create = key_sub.add_parser('create', help=tr('Create API key'), description=help_text.title('keys create'), epilog=help_text.details('keys create'), formatter_class=argparse.RawDescriptionHelpFormatter)
    create.add_argument('--name', required=True, type=key_name, help=tr('Key name'))
    create.add_argument('--expires-in-days', required=True, type=expiry_days, help=tr('Validity in days (1–365)'))
    revoke = key_sub.add_parser('revoke', help=tr('Revoke API key'), description=help_text.title('keys revoke'), epilog=help_text.details('keys revoke'), formatter_class=argparse.RawDescriptionHelpFormatter)
    revoke.add_argument('key_id', type=int, help=tr('Key ID'))
    return p


def output(data, path=None):
    text = json.dumps(data, ensure_ascii=False, indent=2)
    print(text)
    if path:
        path.write_text(text + '\n', encoding='utf-8')


def run(args, client, interval):
    cmd = args.command
    if cmd == 'register':
        output(client.request('POST', '/v1/auth/registration', {
            'name': args.name, 'surname': args.surname, 'login': args.login,
            'password': getpass.getpass(tr('Password: '))}))
    elif cmd == 'login':
        tokens = client.request('POST', '/v1/auth/login', {
            'login': args.login, 'password': getpass.getpass(tr('Password: '))})
        save_session(client.url, tokens)
        print(tr('Login successful.'))
    elif cmd == 'refresh':
        client.refresh()
        print(tr('Session refreshed.'))
    elif cmd == 'logout':
        save_session(client.url, {})
        print(tr('Logged out locally.'))
    elif cmd == 'health':
        output(client.request('GET', '/health'))
    elif cmd == 'keys':
        if args.key_command == 'list':
            output(client.request('GET', '/v1/api-keys', auth=True))
        elif args.key_command == 'create':
            output(client.request('POST', '/v1/api-keys', {
                'name': args.name, 'expires_in_days': args.expires_in_days}, auth=True))
        elif args.key_command == 'revoke':
            client.request('DELETE', f'/v1/api-keys/{args.key_id}', auth=True)
            print(tr('API key revoked.'))
    elif cmd == 'list':
        output(client.request('GET', '/v1/project', auth=True, allow_api_key=True))
    elif cmd == 'get':
        output(client.request('GET', f'/v1/project/{args.project_id}', auth=True, allow_api_key=True), args.output)
    elif cmd == 'analyze':
        data = client.request('POST', '/v1/project', {
            'name': args.name, 'repository_url': args.url, 'branch': args.branch}, auth=True, allow_api_key=True)
        project_id = data['id']
        print(f"{tr('Project ID')}: {project_id}", file=sys.stderr)
        if not args.no_wait:
            print(tr('Waiting for analysis... (Ctrl+C stops polling, not analysis)'), file=sys.stderr)
            while data['status'] == 'pending':
                time.sleep(interval)
                data = client.request('GET', f'/v1/project/{project_id}', auth=True, allow_api_key=True)
            if data['status'] not in ('completed', 'failed'):
                raise ApiError(tr('Unknown project status: {status}').format(status=data['status']))
        output(data, args.output)
        return int(data['status'] == 'failed')
    return 0


def execute(argv, session_api_key=None, session_jwt=False):
    previous_language = i18n.LANG
    keep_language = False
    try:
        bootstrap = argparse.ArgumentParser(add_help=False)
        bootstrap.add_argument('--lang', choices=('en', 'ru'))
        early, remaining = bootstrap.parse_known_args(argv)
        if early.lang:
            i18n.select_language(early.lang)
        args = parser().parse_args((['--lang', early.lang] if early.lang else []) + remaining)
        if args.command == 'language':
            save_language(args.language)
            keep_language = True
            print(tr('Language saved.'))
            return 0
        url, timeout, interval = load_config()
        if args.api_key is not None and args.command not in ('list', 'get', 'analyze'):
            raise ApiError(tr('--api-key is only supported for list, get and analyze.'))
        api_key = None if args.jwt else (args.api_key if args.api_key is not None else
            session_api_key if session_api_key is not None else
            None if session_jwt else os.environ.get('PIAPAV_API_KEY') or None)
        if api_key is not None and (not api_key.strip() or any(ord(c) < 33 or ord(c) > 126 for c in api_key)):
            if args.command in ('list', 'get', 'analyze'):
                raise ApiError(tr('Invalid API key format.'))
        client = Client(url, timeout, api_key=api_key)
        try:
            return run(args, client, interval)
        finally:
            client.close()
    except KeyboardInterrupt:
        print('\n' + tr('Interrupted. Submitted analysis continues on the server.'), file=sys.stderr)
        return 130
    except (ApiError, httpx.HTTPError, OSError, ValueError, KeyError) as error:
        print(tr('Error: {error}').format(error=tr(str(error))), file=sys.stderr)
        return 1
    finally:
        if not keep_language:
            i18n.select_language(previous_language)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        bootstrap = argparse.ArgumentParser(add_help=False)
        bootstrap.add_argument('--lang', choices=('en', 'ru'))
        early, remaining = bootstrap.parse_known_args(argv)
        if remaining[:1] == ['language'] and len(remaining) == 2 and remaining[1] in ('en', 'ru'):
            initialize_language(remaining[1])
        else:
            initialize_language(early.lang)
        startup = argparse.ArgumentParser(add_help=False)
        auth = startup.add_mutually_exclusive_group()
        auth.add_argument('--api-key')
        auth.add_argument('--jwt', action='store_true')
        mode, commands = startup.parse_known_args(remaining)
        if not commands:
            if mode.api_key is not None and (not mode.api_key.strip() or any(ord(c) < 33 or ord(c) > 126 for c in mode.api_key)):
                print(tr('Error: {error}').format(error=tr('Invalid API key format.')), file=sys.stderr)
                return 1
            url, _, _ = load_config()
            return run_shell(lambda args: execute(args, session_api_key=mode.api_key, session_jwt=mode.jwt), VERSION, url)
        return execute(argv)
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError, KeyError) as error:
        print(tr('Error: {error}').format(error=tr(str(error))), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
