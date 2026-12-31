"""Command line interface for GameProbe."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from .scenarios import SCENARIOS
from .runner import run

def main():
    parser = argparse.ArgumentParser(description='Offline game QA runner')
    parser.add_argument('--exe', default='supertuxkart')
    parser.add_argument('--scenario', choices=SCENARIOS, required=True)
    parser.add_argument('--output', type=Path, default=Path('results'))
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    target = args.output / (stamp + '-' + args.scenario + '-' + uuid4().hex[:8])
    result = run(args.exe, SCENARIOS[args.scenario], target)
    print(result['status'], result['reason'], target)
    return {'PASS': 0, 'FAIL': 1, 'BLOCKED': 2, 'INCONCLUSIVE': 3}[result['status']]

if __name__ == '__main__':
    raise SystemExit(main())
