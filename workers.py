from multiprocessing import Process
from utils.worker import Worker
from GPU_Controller.GPU_Handler import GPU_handler
from utils.logger_config import setup_logging
import logging

# Setup colorful logging for workers
setup_logging("workers.log")
logger = logging.getLogger(__name__)

def start_worker(gpu_id):
    logger.info(f"🚀 Starting worker on GPU {gpu_id}")
    worker = Worker(gpu_id)
    worker.run()

if __name__ == "__main__":
    logger.info("🚀 Initializing workers...")
    gpu_handler = GPU_handler()
    num_gpus = gpu_handler.get_gpu_count()
    logger.info(f"✅ Found {num_gpus} GPU(s) available")

    processes = []
    for gpu_id in range(num_gpus):
        logger.info(f"📦 Creating worker process for GPU {gpu_id}...")
        p = Process(target=start_worker, args=(gpu_id,))
        p.start()
        processes.append(p)
        logger.info(f"✅ Worker process for GPU {gpu_id} started")

    logger.info(f"✅ All {num_gpus} worker processes started successfully")
    
    try:
        for p in processes:
            p.join()
    except KeyboardInterrupt:
        logger.info("🛑 Shutting down workers...")
        for p in processes:
            p.terminate()
        logger.info("✅ All workers terminated")
