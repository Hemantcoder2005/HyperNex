import GPUtil
import time
from GPU_Controller.GPU import GPU
from functools import wraps
import logging
logger = logging.getLogger(__name__)


def refresh_gpus(func):
    """Decorator to refresh GPU state before running the function."""
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        real_gpus = GPUtil.getGPUs()
        for gpu_obj, real_gpu in zip(self.gpus, real_gpus):
            gpu_obj.refresh(real_gpu)
        return func(self, *args, **kwargs)
    return wrapper


class GPU_handler:
    def __init__(self):
        """Initialize by fetching all GPU info."""
        self.gpus = [GPU(g) for g in GPUtil.getGPUs()]
        self.start_timer = []
        self.gpu_usage_memory_start = []

        self.util_threshold = 50

    @refresh_gpus
    def get_gpu_info(self, gpu_id=None, formatted=True):
        if gpu_id is not None:
            for gpu in self.gpus:
                if gpu.get('id', formatted=False) == gpu_id:
                    return gpu.as_dict(formatted)
            return None
        return [gpu.as_dict(formatted) for gpu in self.gpus]

    @refresh_gpus
    def isGPUAvailable(self, gpu_id=None):
        if gpu_id is not None:
            return any(gpu.get('id', formatted=False) == gpu_id for gpu in self.gpus)
        return len(self.gpus) > 0

    @refresh_gpus
    def get_available_gpus(self):
        return [gpu.as_dict() for gpu in self.gpus if gpu.get('memoryFree', formatted=False) > 0]

    @refresh_gpus
    def isAnyGPUAvailable(self):
        return len(self.get_available_gpus()) > 0

    @refresh_gpus
    def get_gpu_count(self):
        return len(self.gpus)

    @refresh_gpus
    def start_monitoring(self):
        self.start_timer = [time.time()] * self.get_gpu_count()
        self.gpu_usage_memory_start = [gpu.get('memoryUsed', formatted=False) for gpu in self.gpus]

    @refresh_gpus
    def stop_monitoring(self):
        elapsed_time = [time.time() - start for start in self.start_timer]
        gpu_usage_memory = [
            gpu.get('memoryUsed', formatted=False) - start
            for gpu, start in zip(self.gpus, self.gpu_usage_memory_start)
        ]
        return elapsed_time, gpu_usage_memory, [gpu.as_dict() for gpu in self.gpus]

    @refresh_gpus
    def get_best_gpu(self) -> int:
        try:
            best_gpu = [101,None]
            for gpu in self.gpus:
                gpu_dict = gpu.as_dict()
                gpu_util = float(gpu_dict['GPU util.'].split('%')[0])
                if gpu_util < best_gpu[0]:
                    best_gpu = [gpu_util,int(gpu_dict['ID'])]    
            if best_gpu[0] < self.util_threshold:
                logger.info(f"Best GPU: {best_gpu[1]} with utilization: {best_gpu[0]}%")
                print(f"Best GPU: {best_gpu[1]} with utilization: {best_gpu[0]}%")
                return best_gpu[1]
        except Exception as e:
            logger.error(f"Error getting best GPU: {e}")
        return None
    
    @refresh_gpus
    def isGPU_util_less(self,gpu_id):
        try:
            gpu = self.gpus[gpu_id]
            gpu_dict = gpu.as_dict()
            gpu_util = float(gpu_dict['GPU util.'].split('%')[0])
            if gpu_util < self.util_threshold:
                return True
            return False
        except Exception as e:
            logger.error(f"Error getting best GPU: {e}")
            return None