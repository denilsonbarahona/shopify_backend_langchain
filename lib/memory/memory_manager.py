from typing import Optional
from langgraph.checkpoint.redis import RedisSaver
from langgraph.checkpoint.memory import InMemorySaver

class MemoryManager:
    def __init__(self, redis_url: Optional[str] = None):
        if redis_url:
            saver = RedisSaver(redis_url=redis_url)
            saver.setup()
            self.checkpointer = saver
        else:
            self.checkpointer = InMemorySaver()

    def get_checkpointer(self):
        return self.checkpointer
