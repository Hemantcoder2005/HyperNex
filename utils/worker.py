

from utils.redis_handler import RedisHandler
from GPU_Controller.GPU_Handler import GPU_handler
import logging
from time import sleep
from utils.websocketHandler import WebsocketHandler
logger = logging.getLogger(__name__)
class Worker:
    def __init__(self,gpuNumber = None):
        self.redis = RedisHandler()
        self.gpu_handler = GPU_handler()
        self.gpu_number = gpuNumber
        self.websocketHandler = WebsocketHandler()
        self.websocketHandler.start()

    def run(self):
        # Removed startup logging to save space
        while True:
            try:
                isGPU_util_less = self.gpu_handler.isGPU_util_less(self.gpu_number)
                if isGPU_util_less is None:
                    logger.error("No GPU ID exist")
                    break
                if not isGPU_util_less:
                    sleep(0.4)
                    continue
                task = self.redis.get_task()
                if not task:
                    sleep(0.4)
                    continue
                # Removed all normal operation logging to save space
                task.run(self.gpu_number,self.websocketHandler)
            except KeyboardInterrupt:
                logger.info("Shutting down worker...")
                break
            except Exception as e:
                logger.error(f"Error running task: {e}")
            
