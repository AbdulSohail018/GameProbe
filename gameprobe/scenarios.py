"""Repeatable offline SuperTuxKart scenarios."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Scenario:
    title: str
    args: tuple[str, ...]
    timeout: int

def race(seconds=30, racers=4, resolution=None):
    args = ('--track=farm', '--kart=tux', f'--numkarts={racers}',
            '--seed=42', '--race-now', f'--profile-time={seconds}')
    return args + (('--windowed', f'--screensize={resolution}') if resolution else ('--no-graphics',))

SCENARIOS = {
    'SMOKE-01': Scenario('Game executable/version', ('--version',), 30),
    'AUTO-01': Scenario('Seeded AI race without rendering', race(), 120),
    'PT-001': Scenario('1080p AI race', race(60, 8, '1920x1080'), 180),
    'PT-011': Scenario('720p AI race', race(60, 8, '1280x720'), 180),
    'PT-009': Scenario('Two-hour AI profile soak', race(7200, 8, '1920x1080'), 7500),
    'PT-016': Scenario('Native replay benchmark (STK 1.5)', ('--benchmark',), 600),
}
