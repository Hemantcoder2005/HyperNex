from enum import Enum
import uuid
import logging
import json
from utils.VectorDB import VectorDB
from utils.Prompt_template import prompt_template
from langchain_ollama import OllamaLLM
from utils.websocketHandler import WebsocketHandler
logger = logging.getLogger(__name__)

import os
from dotenv import load_dotenv
load_dotenv()

OLLAMA_START_PORT = int(os.getenv("OLLAMA_START_PORT", 11434))
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.1")
class ChatTask:
    def __init__(self, log_vectorDB: VectorDB, prompt: str, user_id: str, chat_id: str, isVIP: bool = False, limit: int = 10):
        self.log_vectorDB = log_vectorDB
        self.prompt = prompt
        self.user_id = user_id
        self.chat_id = chat_id
        self.isVIP = isVIP
        self.limit = limit
        self.system_text = ""

    def prepare_task(self) -> bool:
        try:
            success, message, time_elapsed = self.log_vectorDB.fetch_by_similarity(
                text=self.prompt,
                top_k=self.limit,
                where={"user_id": self.user_id}
            )
            if not success:
                return False
            self.system_text = prompt_template(logs=message, user_message=self.prompt)
            # Removed all system_text logging to save space
        except Exception as e:
            logger.error(f"Error fetching data by similarity: {e}")
            return False
        return True

    def run(self, GPU_number: int = 0,websocketHandler: WebsocketHandler = None,task_id: str = None):
        OLLAMA_PORT = OLLAMA_START_PORT + GPU_number
        try:
            # Removed all normal operation logging to save space
            llm = OllamaLLM(model="llama3.1",base_url=f"http://localhost:{OLLAMA_PORT}")
            for chunk in llm.stream(self.system_text):
                websocketHandler.send_message(chunk,task_id)
            return True
        except Exception as e:
            logger.error(f"Error running task: {e}")
            return False

    def serialize(self):
        return json.dumps({
            "prompt": self.prompt,
            "user_id": self.user_id,
            "chat_id": self.chat_id,
            "isVIP": self.isVIP,
            "limit": self.limit,
            "system_text": self.system_text
        })

    @classmethod
    def deserialize(cls, data, log_vectorDB: VectorDB = None):
        obj = json.loads(data)
        instance = cls(
            log_vectorDB=log_vectorDB,
            prompt=obj["prompt"],
            user_id=obj["user_id"],
            chat_id=obj["chat_id"],
            isVIP=obj["isVIP"],
            limit=obj["limit"]
        )
        instance.system_text = obj["system_text"]
        return instance

    def __str__(self):
        return f"Prompt: {self.prompt}\nUser ID: {self.user_id}\nChat ID: {self.chat_id}\nLimit: {self.limit}\nIs VIP: {self.isVIP}"

    def __repr__(self):
        return self.__str__()


class TaskType(Enum):
    ChatTask = ChatTask


class Task:
    def __init__(self, task_type, parms: dict):
        self.task_id = uuid.uuid4().hex
        self.Task_type = task_type
        self.task = task_type.value(**parms)
        self.isVIP = self.task.isVIP

    def prepare_task(self):
        return self.task.prepare_task()

    def serialize(self):
        return json.dumps({
            "task_id": self.task_id,
            "task_type": self.Task_type.name,
            "task_data": self.task.serialize(),
            "isVIP": self.isVIP
        })
    
    def run(self, GPU_number: int = None,websocketHandler: WebsocketHandler = None):
        try:
            if GPU_number is None:
                logger.error("No GPU number provided")
                return False
            # Removed all normal operation logging to save space
            if self.task.run(GPU_number,websocketHandler,self.task_id):
                return True
            return False
        except Exception as e:
            logger.error("Error in running task " + str(e))
        return False

    @classmethod
    def deserialize(cls, data, log_vectorDB: VectorDB = None):
        try:
            obj = json.loads(data)
            task_cls = getattr(TaskType, obj["task_type"]).value
            task_instance = task_cls.deserialize(obj["task_data"], log_vectorDB)
            instance = cls(getattr(TaskType, obj["task_type"]), {
                "log_vectorDB": log_vectorDB,
                "prompt": task_instance.prompt,
                "user_id": task_instance.user_id,
                "chat_id": task_instance.chat_id,
                "isVIP": task_instance.isVIP,
                "limit": task_instance.limit
            })
            instance.task_id = obj["task_id"]
            instance.isVIP = obj["isVIP"]
            instance.task = task_instance
            return instance
        except Exception as e:
            logger.error(f"Error deserializing task: {e}")
            return None


if __name__ == "__main__":
    dummy_vectorDB = VectorDB()
    t = Task(TaskType.ChatTask, {
        "log_vectorDB": dummy_vectorDB,
        "prompt": "hello",
        "user_id": "123",
        "chat_id": "123",
        "isVIP": True,
        "limit": 10
    })
    s = t.serialize()
    d = Task.deserialize(s, dummy_vectorDB)
    logger.info(f"Serialized: {s}")
    logger.info(f"Deserialized: {d}")