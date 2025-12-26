from fastapi import FastAPI
import logging
from utils.redis_handler import RedisHandler
logging.basicConfig(
    level=logging.INFO,  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

class Register_APPS:
    def __init__(self,app:FastAPI,MODELS,redis_handler:RedisHandler):
        self.app = app
        self.MODELS = MODELS
        self.redis_handler = redis_handler
    def register_all(self):
        logging.info("Starting to register all routes...")
        
        from routes.routeTest import ping_router
        self.app.include_router(ping_router, tags=["ping"])


        from routes.routeEmotions import create_Emotions_router
        from routes.routeLogging import create_logging_router
        from routes.routeTask import create_Task_router
        from routes.routeChat import create_Chat_router
        if "GoEmotionModel" in self.MODELS:
            self.app.include_router(create_Emotions_router(self.MODELS["GoEmotionModel"]), tags=["emotions"], prefix="/api/emotions")
        if "log_vector_db" in self.MODELS:
            self.app.include_router(create_logging_router(self.MODELS["log_vector_db"]), tags=["logging"], prefix="/api/logs")
            self.app.include_router(create_Task_router(self.MODELS["log_vector_db"],self.redis_handler), tags=["task"], prefix="/api/tasks")
        self.app.include_router(create_Chat_router(),tags=["chat"],prefix="/ws")
        logging.info("All routes registered successfully.")

    def get_all_routes(self):
        return self.app.routes