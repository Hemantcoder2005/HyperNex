import os
import asyncio
import websockets
import json
import threading
import logging
import time

logger = logging.getLogger(__name__)

class WebsocketHandler:
    def __init__(self):
        self.url = os.getenv("WEBSOCKET_URL")
        self.auth_key = os.getenv("AUTH_KEY")
        self.websocket = None
        self.loop = None
        self.last_error_log_time = 0
        self.error_log_interval = 60  # Only log errors every 60 seconds

    async def connect_forever(self):
        connected = False
        while True:
            try:
                async with websockets.connect(self.url) as ws:
                    self.websocket = ws
                    await ws.send(json.dumps({
                        "key": self.auth_key,
                        "type": "speaker"
                    }))
                    if not connected:
                        # Removed connection success logging to save space
                        connected = True
                    # Keep connection alive
                    while True:
                        await asyncio.sleep(1)
            except Exception as e:
                connected = False
                current_time = time.time()
                # Only log connection errors every 60 seconds to avoid log spam
                if current_time - self.last_error_log_time > self.error_log_interval:
                    logger.warning(f"❌ WebSocket connection error, retrying... {type(e).__name__}")
                    self.last_error_log_time = current_time
                await asyncio.sleep(2)

    def start(self):
        # Start asyncio event loop in a background thread
        def run_loop():
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            self.loop.run_until_complete(self.connect_forever())

        threading.Thread(target=run_loop, daemon=True).start()

    def send_message(self, message, task_id):
        # Send message from another class safely
        if self.loop and self.websocket:
            asyncio.run_coroutine_threadsafe(
                self.websocket.send(json.dumps({
                    "message": message,
                    "task_id": task_id
                })), self.loop
            )
        # Removed verbose warning log - websocket not ready is expected during startup