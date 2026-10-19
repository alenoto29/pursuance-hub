"""Update one owned TOML table without rewriting unrelated user configuration."""
import re
import tomllib
from storage import atomic_auth


def table_path(header):
    parsed = tomllib.loads(header + '\n__duocodex_marker__ = 1\n')
    keys = []
    while isinstance(parsed, dict) and '__duocodex_marker__' not in parsed:
        if len(parsed) != 1:
            return ()
        key, parsed = next(iter(parsed.items()))
        keys.append(key)
    return tuple(keys)


def update_config(path, defaults, section):
    if path.exists():
        current = path.read_text()
        tomllib.loads(current)  # Malformed input is preserved and rejected.
        lines = current.splitlines(keepends=True)
        output, removing = [], False
        for line in lines:
            if re.match(r'^\s*\[', line):
                try:
                    keys = table_path(line.strip())
                except tomllib.TOMLDecodeError:
                    keys = ()
                removing = keys[:2] == ('mcp_servers', 'duocodex')
            if not removing:
                output.append(line)
        contents = ''.join(output).rstrip() + '\n' + section
    else:
        contents = defaults
    tomllib.loads(contents)
    atomic_auth(path, contents.encode())
