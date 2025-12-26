from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.register_routes import Register_APPS
from utils.VectorDB import VectorDB
from utils.logger_config import setup_logging
import logging
import os
from datetime import datetime
from dotenv import load_dotenv
from redis import Redis

load_dotenv()

# Setup colorful logging
setup_logging("main.log")
import logging as std_logging
std_logging = std_logging  # Keep the import for backwards compatibility

# Get logger for this module
logger = std_logging.getLogger(__name__)

MODELS = {}

# Removed startup logging to save space
app = FastAPI()

# Setting up CORS middleware with all origins, methods, and headers allowed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

from utils.redis_handler import RedisHandler

redis_handler = RedisHandler()
# Removed initialization logging to save space





# loading model process
from GPU_Controller.GPU_Handler import GPU_handler
gpu_handler = GPU_handler()
if(not gpu_handler.isGPUAvailable()):
    logger.error("❌ No GPU available")
    exit(1)
# Removed initialization logging to save space

# Model loading Stage

# Model1- Goemotion Model
# gpu_handler.start_monitoring()
# from Models.GoEmotionModel import GoEmotionModel
# goemotion_model = GoEmotionModel()
# goemotion_model.load_model()
# goemotion_model.gpu_state = gpu_handler.stop_monitoring()
# MODELS[goemotion_model.name] = goemotion_model


# Removed loading logs to save space
log_vector_db = VectorDB(collection_name="log_vector_db")
MODELS["log_vector_db"] = log_vector_db

chat_vector_db = VectorDB(collection_name="chat_vector_db")
MODELS["chat_vector_db"] = chat_vector_db

# Register Routes 
# Removed registration logging to save space
register_apps = Register_APPS(app,MODELS,redis_handler)
register_apps.register_all()

# Register Middlewares
from middleware.register_middlewares import MIDDLEWARES
middlewares = MIDDLEWARES(app)
middlewares.register_all()


if __name__ == "__main__":
    import uvicorn
    import logging.config
    from utils.logger_config import get_log_directory
    
    # Ensure date-based log directory exists
    get_log_directory()
    
    # Configure uvicorn to use our logging
    log_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "()": "uvicorn.logging.DefaultFormatter",
                "fmt": "%(asctime)s - %(levelprefix)s%(message)s",
                "use_colors": True,
            },
            "access": {
                "()": "uvicorn.logging.AccessFormatter",
                "fmt": '%(asctime)s - ACCESS - %(client_addr)s - "%(request_line)s" %(status_code)s',
            },
        },
        "handlers": {
            "default": {
                "formatter": "default",
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stdout",
            },
            "access": {
                "formatter": "access",
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stdout",
            },
            "file_default": {
                "formatter": "default",
                "class": "logging.handlers.RotatingFileHandler",
                "filename": f"logs/{datetime.now().strftime('%Y%m%d')}/main.log",
                "maxBytes": 10*1024*1024,
                "backupCount": 5,
                "encoding": "utf-8",
            },
            "file_access": {
                "formatter": "access",
                "class": "logging.handlers.RotatingFileHandler",
                "filename": f"logs/{datetime.now().strftime('%Y%m%d')}/main.log",
                "maxBytes": 10*1024*1024,
                "backupCount": 5,
                "encoding": "utf-8",
            },
        },
        "loggers": {
            "": {"handlers": ["default", "file_default"], "level": "INFO"},
            "uvicorn": {"handlers": ["default", "file_default"], "level": "INFO", "propagate": False},
            "uvicorn.error": {"handlers": ["default", "file_default"], "level": "INFO", "propagate": False},
            "uvicorn.access": {"handlers": ["access", "file_access"], "level": "INFO", "propagate": False},
        },
    }
    
    uvicorn.run(app, host="127.0.0.1", port=8000, log_config=log_config)