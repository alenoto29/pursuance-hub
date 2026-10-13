"""Legacy entry point retained to fail closed until a native policy adapter exists.

A language server can execute project plugins with OS authority. Blocking LSP
workspace/applyEdit cannot enforce the session filesystem/network/approval policy.
"""


def query(path, workspace, operation, line=0, character=0, bin_dir=None, timeout=15):
    raise ValueError('LSP disabled: native session policy and subprocess sandbox mapping are unavailable')
