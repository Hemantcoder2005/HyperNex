import subprocess
import time
import sys
from utils.logger_config import setup_logging
import logging
from run_ollama import OllamaManager
# Setup colorful logging for server
setup_logging("server.log")
logger = logging.getLogger(__name__)

def run_process(command):
    return subprocess.Popen([sys.executable, command])

if __name__ == "__main__":

    manager = OllamaManager()
    manager.start_all()

    # Wait until all Ollama servers are running
    while not manager.all_running():
        print("Waiting for all Ollama servers to start...")
        time.sleep(5)

    logger.info("All Ollama servers are running properly! You can now run server.py or other tasks.")

    # Removed verbose startup logging to save space
    main_process = run_process("main.py")

    # Optional: Wait a few seconds for the main server to start
    time.sleep(5)

    workers_process = run_process("workers.py")

    try:
        # Keep both running
        main_process.wait()
        workers_process.wait()
    except KeyboardInterrupt:
        logger.info("🛑 Shutting down both processes...")
        main_process.terminate()
        workers_process.terminate()
