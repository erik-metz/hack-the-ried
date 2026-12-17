"""Docker healthcheck for map_collector.py: healthy after a recent successful cycle.

Prints the reason so `docker inspect` shows why the adapter is unhealthy.
"""
import json
import sys
import time
from pathlib import Path

MAX_AGE = 660  # Two missed five-minute cycles plus margin.


def main(path='/tmp/rhein-map-status.json', now=None):
    now = now or time.time()
    try:
        state = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        print('no completed map cycle yet')
        return 1
    last = state.get('last_success')
    if not state.get('ok'):
        since = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(state.get('failing_since') or now))
        print(f"failing since {since}: {state.get('error') or 'unknown error'}")
    elif last:
        print(f"ok: discovered={state.get('discovered')} fresh={state.get('fresh')}")
    if last and now - last < MAX_AGE:
        return 0
    return 1


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:2]))
