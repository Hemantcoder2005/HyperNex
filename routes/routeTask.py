from fastapi import APIRouter
from fastapi.responses import JSONResponse 
from utils.VectorDB import VectorDB
from dotenv import load_dotenv
import os
from utils.Task import Task,ChatTask,TaskType
from utils.redis_handler import RedisHandler
load_dotenv()

MAX_PROMPT_CHARS = int(os.getenv("MAX_PROMPT_CHARS", 4000))
def create_Task_router(log_vectorDB:VectorDB,redis_handler:RedisHandler):
    router = APIRouter()


    @router.post("/chat")
    def chat(request: dict):
        required_fileds = ["prompt","user_id","chat_id","limit"]
        for field in required_fileds:
            if field not in request:
                return JSONResponse(status_code=400, content={"message": f"Missing field: {field}"})
        isVIP = request.get("isVIP", False)
        request["log_vectorDB"] = log_vectorDB
        request["isVIP"] = isVIP

        if type(request["prompt"]) != str or type(request["user_id"]) != str or type(request["chat_id"]) != str or type(request["limit"]) != int or type(request["isVIP"]) != bool :
            return JSONResponse(status_code=400, content={"message": "Invalid field type."})
        if len(request["prompt"]) > MAX_PROMPT_CHARS:
            return JSONResponse(status_code=400, content={"message": f"Text exceeds maximum length of {MAX_PROMPT_CHARS} characters."})
        task = Task(TaskType.ChatTask,request)
        if task.prepare_task() and redis_handler.put_task(task):
            return JSONResponse(status_code=200, content={"message": "Task created successfully.","task_id":task.task_id})
        else:
            return JSONResponse(status_code=500, content={"message": "Failed to create task."})
    return router