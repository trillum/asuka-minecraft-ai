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
            self.memory_log.append(summary)
            self.last_behavior = summary

    def get_memory_context(self):
        return "\n".join([f"- {entry}" for entry in self.memory_log])

memory = MemoryManager()
event_log = []
messages = []

def add_message(role, content):
    messages.append({'role': role, 'content': content})
    