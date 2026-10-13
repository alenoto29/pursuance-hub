"""Bounded cleanup for processes created in owned POSIX process groups."""
import asyncio
import os
import signal


async def close_process(process, grace=1):
    if process is None or getattr(process, '_duocodex_closed', False):
        return
    # Kill group even if root exited: children may still hold sockets/stdout.
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(process.pid, sig)
        except ProcessLookupError:
            pass
        try:
            await asyncio.wait_for(process.wait(), grace)
        except asyncio.TimeoutError:
            continue
        if sig == signal.SIGKILL:
            process._duocodex_closed = True
            break
        await asyncio.sleep(min(grace, .05))
