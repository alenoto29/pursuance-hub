"""Pinned wrapper command surface; unknown options never bypass ownership."""
ALIASES = {'e': 'exec', 'a': 'apply', 'cloud-tasks': 'cloud'}
COMMANDS = {
    'exec': 'unsupported', 'review': 'unsupported', 'resume': 'interactive', 'fork': 'interactive',
    'completion': 'local', 'features': 'local', 'apply': 'local', 'sandbox': 'local',
    'archive': 'local', 'unarchive': 'local', 'delete': 'local',
    'login': 'managed', 'status': 'managed', 'tools': 'managed', 'build': 'managed',
    'doctor': 'managed', 'queue': 'unsupported', 'logout': 'unsupported',
    'update': 'unsupported', 'app-server': 'unsupported', 'remote-control': 'unsupported',
    'app': 'unsupported', 'cloud': 'unsupported', 'agents': 'unsupported',
    'mcp': 'unsupported', 'plugin': 'unsupported', 'debug': 'unsupported',
    'execpolicy': 'unsupported', 'migrate-rollouts': 'unsupported',
    'responses-api-proxy': 'unsupported', 'stdio-to-uds': 'unsupported',
    'exec-server': 'unsupported', 'tcp-tunnel': 'unsupported',
}
VALUE_OPTIONS = {'-c', '--config', '-m', '--model', '-p', '--profile', '-s', '--sandbox',
                 '-a', '--ask-for-approval', '-C', '--cd', '--enable', '--disable',
                 '--add-dir', '-i', '--image', '--bucket', '--color'}
FLAGS = {'--search', '--full-auto', '--no-alt-screen', '--no-daemon', '--oss',
         '--dangerously-bypass-approvals-and-sandbox', '--help', '-h', '--version', '-V'}


def classify(arguments):
    index = 0
    while index < len(arguments):
        token = arguments[index]
        if token == '--':
            return 'interactive', None
        if token.startswith('-'):
            option = token.split('=', 1)[0]
            if option in VALUE_OPTIONS:
                index += 1 if '=' in token else 2
                if index > len(arguments):
                    raise ValueError('Missing global option value.')
                continue
            if option not in FLAGS:
                raise ValueError('Unsupported global option: ' + option)
            index += 1
            continue
        command = ALIASES.get(token, token)
        if command in COMMANDS:
            kind = COMMANDS[command]
            if kind == 'unsupported':
                raise ValueError('Command unsupported by managed ownership: ' + command)
            return kind, command
        return 'interactive', None  # Upstream freeform prompt, never a guessed command.
    return 'interactive', None


def management_arguments(arguments, command):
    index = 0
    while index < len(arguments):
        token = arguments[index]
        option = token.split('=', 1)[0]
        if option in VALUE_OPTIONS:
            index += 1 if '=' in token else 2
        elif token.startswith('-'):
            index += 1
        else:
            if ALIASES.get(token, token) == command:
                return arguments[index:]
            break
    raise ValueError('Managed command dispatch is ambiguous.')
