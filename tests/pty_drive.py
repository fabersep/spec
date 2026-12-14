"""Run a command in a real pseudo-terminal and answer its prompts (test helper).

Usage: python3 pty_drive.py '<json steps>' <command> [args...]
Each step is [regex, keys]: wait until the output (since the previous step) matches
regex, then type keys. Prints the full output and exits with the child's status.
Not a test module itself (no test_ prefix), so unittest discovery skips it.
"""
import json
import os
import pty
import re
import select
import sys
import time


def main():
    steps = json.loads(sys.argv[1])
    cmd = sys.argv[2:]
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp(cmd[0], cmd)
    out = b""
    seen = 0
    deadline = time.time() + 20
    for pattern, keys in steps:
        rx = re.compile(pattern.encode())
        while not rx.search(out, seen):
            if time.time() > deadline:
                sys.stdout.write(out.decode(errors="replace"))
                sys.stdout.write(f"\n[pty_drive] timed out waiting for {pattern!r}\n")
                os.kill(pid, 9)
                sys.exit(124)
            r, _, _ = select.select([fd], [], [], 0.1)
            if r:
                try:
                    chunk = os.read(fd, 65536)
                except OSError:
                    chunk = b""
                if not chunk:
                    break
                out += chunk
        seen = len(out)
        time.sleep(0.15)
        os.write(fd, keys.encode())
    status = None
    while True:
        r, _, _ = select.select([fd], [], [], 0.2)
        if r:
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                chunk = b""
            if chunk:
                out += chunk
                continue
        done, st = os.waitpid(pid, os.WNOHANG)
        if done:
            status = st
            break
        if time.time() > deadline:
            os.kill(pid, 9)
            _, status = os.waitpid(pid, 0)
            break
    sys.stdout.write(out.decode(errors="replace"))
    sys.exit(os.waitstatus_to_exitcode(status))

if __name__ == "__main__":
    main()
