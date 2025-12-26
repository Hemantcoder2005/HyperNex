import subprocess
import os
import requests
import time
import threading
from GPU_Controller.GPU_Handler import GPU_handler

class OllamaManager:
    def __init__(self, base_port=11434, max_retries=5, retry_delay=5):
        self.base_port = base_port
        self.gpu_handler = GPU_handler()
        self.gpu_count = self.gpu_handler.get_gpu_count()
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.processes = {}  # gpu_id -> subprocess.Popen
        self.lock = threading.Lock()

    def is_running(self, port: int) -> bool:
        """Check if Ollama is running on a port."""
        try:
            response = requests.get(f"http://localhost:{port}", timeout=2)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False

    def _start_ollama(self, gpu_id: int, port: int):
        """Internal method to start Ollama on a GPU with retries."""
        if self.is_running(port):
            print(f"Ollama already running on GPU {gpu_id}, port {port}. Skipping...")
            return

        env = os.environ.copy()
        env["CUDA_VISIBLE_DEVICES"] = str(gpu_id)
        command = ["ollama", "run", "--port", str(port)]

        retries = 0
        while retries < self.max_retries:
            print(f"Starting Ollama on GPU {gpu_id}, port {port} (Attempt {retries+1})...")
            process = subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            time.sleep(5)

            if self.is_running(port):
                print(f"Ollama started successfully on GPU {gpu_id}, port {port}")
                with self.lock:
                    self.processes[gpu_id] = process
                return
            else:
                print(f"Failed to start Ollama on GPU {gpu_id}, port {port}. Retrying in {self.retry_delay}s...")
                process.terminate()
                time.sleep(self.retry_delay)
                retries += 1

        print(f"Could not start Ollama on GPU {gpu_id}, port {port} after {self.max_retries} retries.")

    def start_all(self):
        """Start Ollama on all GPUs using threads."""
        threads = []
        for gpu_id in range(self.gpu_count):
            port = self.base_port + gpu_id
            t = threading.Thread(target=self._start_ollama, args=(gpu_id, port))
            t.start()
            threads.append(t)
        for t in threads:
            t.join()

    def all_running(self) -> bool:
        """Check if all Ollama instances are running."""
        for gpu_id in range(self.gpu_count):
            port = self.base_port + gpu_id
            if not self.is_running(port):
                return False
        return True

    def stop_all(self):
        """Terminate all Ollama processes."""
        with self.lock:
            for gpu_id, process in self.processes.items():
                print(f"Stopping Ollama on GPU {gpu_id}...")
                process.terminate()
            self.processes.clear()


if __name__ == "__main__":
    manager = OllamaManager()
    manager.start_all()

    # Wait until all Ollama servers are running
    while not manager.all_running():
        print("Waiting for all Ollama servers to start...")
        time.sleep(5)

    print("All Ollama servers are running properly! You can now run server.py or other tasks.")
