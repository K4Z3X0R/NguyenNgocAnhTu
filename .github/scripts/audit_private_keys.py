"""Reject private-key material in the current tracked tree; print paths only."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HEADER = re.compile(rb"-----BEGIN " + rb"(?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----")


def main():
    paths = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).split(b'\0')
    failures = []
    for raw in paths:
        if not raw:
            continue
        path = ROOT / raw.decode('utf-8')
        if path.is_file() and HEADER.search(path.read_bytes()):
            failures.append(path.relative_to(ROOT).as_posix())
    for path in failures:
        print('Private key material in tracked file:', path)
    print('Tracked-tree private-key audit:', 'FAIL' if failures else 'PASS')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
