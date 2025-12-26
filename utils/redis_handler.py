from dotenv import load_dotenv
from redis import Redis
import logging
import os
from time import time
from utils.Task import Task
import json
load_dotenv()

logger = logging.getLogger(__name__)
class RedisHandler:
    def __init__(self):
        # Removed connection logging to save space
        self.REDIS_HOST = os.getenv("REDIS_HOST")
        self.REDIS_PORT = os.getenv("REDIS_PORT")
        self.REDIS_TASK_QUEUE = os.getenv("REDIS_TASK_QUEUE")
        self.REDIS_DB_NUMBER = os.getenv("REDIS_DB_NUMBER")
        try:
            self.redis = Redis(host=self.REDIS_HOST, port=self.REDIS_PORT,db=self.REDIS_DB_NUMBER)
            # Removed success logging to save space
        except Exception as e:
            logger.error(f"❌ Failed to connect to Redis: {e}")
            exit(1)

    def put_task(self, task:Task) ->bool:
        try:
            # Removed task queue logging to save space - happens frequently
            serialized = task.serialize()
            self.redis.rpush(self.REDIS_TASK_QUEUE, serialized)
        except Exception as e:
            logger.error(f"❌ Failed to add task to queue: {e}")
            return False
        return True
    

    def get_task(self)->Task:
        try:
            data = self.redis.lpop(self.REDIS_TASK_QUEUE)
            if data:
                return Task.deserialize(data)
            return None
        except Exception as e:
            logger.error(f"❌ Failed to get task from queue: {e}")
            return None 

        