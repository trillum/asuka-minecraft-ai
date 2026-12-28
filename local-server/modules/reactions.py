import itertools
import threading
import time

# Lower number = funnier, so it gets reacted to first
PRIORITY = {
    "player_death": 0,
    "chat_message": 1,
    "advancement_unlocked": 2,
    "animal_tamed": 2,
    "mob_kill": 3,
    "block_break": 4,
}

# Only the newest one of these is worth talking about
LATEST_ONLY = {"player_death", "mob_kill", "block_break"}

MAX_AGE = 30  # seconds until an event is old news
BLOCK_BREAK_COOLDOWN = 30  # seconds between block breaks she looks at


class ReactionQueue:
    """Holds events while Asuka is busy and hands over the best one when she's free."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._pending = []  # (priority, order, arrived_at, event)
        self._order = itertools.count()
        self._ready = threading.Condition()
        self._last_block_break = None

    def put(self, event):
        kind = event.get("event")
        now = self._clock()

        with self._ready:
            if kind == "block_break":
                last = self._last_block_break
                if self._pending or (last is not None and now - last < BLOCK_BREAK_COOLDOWN):
                    return
                self._last_block_break = now

            if kind in LATEST_ONLY:
                self._pending = [p for p in self._pending if p[3].get("event") != kind]

            self._pending.append((PRIORITY.get(kind, 4), next(self._order), now, event))
            self._ready.notify()

    def get(self):
        """Wait for something worth reacting to."""
        with self._ready:
            while True:
                self._drop_old_news()
                if self._pending:
                    best = min(self._pending, key=lambda p: p[:2])
                    self._pending.remove(best)
                    return best[3]
                self._ready.wait()

    def _drop_old_news(self):
        now = self._clock()
        # Chat never expires, being ignored is worse than a late answer
        self._pending = [
            p for p in self._pending
            if p[3].get("event") == "chat_message" or now - p[2] <= MAX_AGE
        ]
