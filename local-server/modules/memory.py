from collections import deque

# === MEMORY MANAGER ===
class MemoryManager:
    def __init__(self, max_days=10):
        self.memory_log = deque(maxlen=max_days)
        self.last_behavior = None

    def update_memory(self, day, behaviors):
        if not behaviors:
            return

        summary = f"Day {day}: {', '.join(behaviors)}"
        if summary != self.last_behavior:
            # One entry per day, so today's gets updated instead of stacking up
            if self.memory_log and self.memory_log[-1].startswith(f"Day {day}:"):
                self.memory_log[-1] = summary
            else:
                self.memory_log.append(summary)
            self.last_behavior = summary

    def get_memory_context(self):
        return "\n".join([f"- {entry}" for entry in self.memory_log])

memory = MemoryManager()
event_log = []
messages = []

MAX_HISTORY = 20

def add_message(role, content):
    messages.append({'role': role, 'content': content})
    # Drop the oldest prompt + reply so she doesn't get slower all session.
    # messages[0] is the system prompt, which always stays.
    while len(messages) > MAX_HISTORY + 1:
        del messages[1:3]
    