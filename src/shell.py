"""Small interactive command loop, sharing the normal CLI dispatcher."""
import os
import shlex
import sys

from i18n import tr
from help_text import shell_help


def split_command(line):
    # Preserve Windows paths, while supporting quoted arguments with spaces.
    lexer = shlex.shlex(line, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = ''
    lexer.escape = ''
    return list(lexer)


def run_shell(execute, version, url):
    print(f'PiaPav CLI v{version}')
    print(f"{tr('Server')}: {url}")
    print(tr('Type help for commands; exit to quit.'))
    while True:
        try:
            line = input('piapav> ')
        except EOFError:
            print()
            return 0
        except KeyboardInterrupt:
            print()
            continue
        try:
            args = split_command(line)
        except ValueError as error:
            print(tr('Error: {error}').format(error=error), file=sys.stderr)
            continue
        if not args:
            continue
        if args in (['exit'], ['quit']):
            return 0
        if args in (['clear'], ['cls']):
            os.system('cls' if os.name == 'nt' else 'clear')
            continue
        if args == ['help']:
            args = ['--help']
        elif args[0] == 'help':
            text = shell_help(' '.join(args[1:]))
            if text is not None:
                print(text)
                continue
            args = args[1:] + ['--help']
        elif len(args) == 2 and args[1] in ('--help', '-h') and shell_help(args[0]) is not None:
            print(shell_help(args[0]))
            continue
        elif args == ['version']:
            args = ['--version']
        try:
            execute(args)
        except SystemExit:
            # argparse uses SystemExit for help and invalid arguments.
            pass
        except KeyboardInterrupt:
            print('\n' + tr('Interrupted. Submitted analysis continues on the server.'), file=sys.stderr)
