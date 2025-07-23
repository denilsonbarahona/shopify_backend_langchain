from typing import Optional
from langgraph.checkpoint.redis import RedisSaver
from langgraph.checkpoint.memory import InMemorySaver
import logging

logger = logging.getLogger(__name__)

class MemoryManager:
    def __init__(self, redis_url: Optional[str] = None, ttl_hours: int = 120):
 
        if redis_url:
            saver = RedisSaver(redis_url=redis_url, ttl={"hours": ttl_hours})
            saver.setup()
            self.checkpointer = saver
            logger.info(f"Redis configurado con TTL de {ttl_hours} horas ({ttl_hours/24:.1f} días)")
        else:
            self.checkpointer = InMemorySaver()
            logger.info("Usando memoria en memoria (sin persistencia)")

    def get_checkpointer(self):
        return self.checkpointer
