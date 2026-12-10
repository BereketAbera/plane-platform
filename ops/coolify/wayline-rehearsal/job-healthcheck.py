"""Beat is ready only when the supervised Celery process handles SIGTERM."""
from pathlib import Path
import signal

# Docker's init process supervises exactly one main child. Checking that child
# avoids matching this health-check command or mistaking Celery import for ready.
children = Path('/proc/1/task/1/children').read_text().split()
assert len(children) == 1
process = Path('/proc') / children[0]
command = process.joinpath('cmdline').read_bytes()
assert b'celery' in command and b'beat' in command
status = dict(line.split(':', 1) for line in process.joinpath('status').read_text().splitlines() if ':' in line)
assert int(status['SigCgt'].strip(), 16) & (1 << (signal.SIGTERM - 1))
