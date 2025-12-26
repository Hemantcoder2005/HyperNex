from fastapi import APIRouter
from fastapi.responses import JSONResponse 
from utils.VectorDB import VectorDB
from datetime import datetime, timezone
import os
from dataclasses import asdict
from dotenv import load_dotenv
load_dotenv()

MAX_PROMPT_CHARS = int(os.getenv("MAX_PROMPT_CHARS", 4000))
def create_logging_router(model: VectorDB):
    router = APIRouter()
    
    def is_utc_string(ts: str) -> bool:
        ts = ts.strip().upper()
        return ts.endswith("Z") or ts.endswith("+00:00") or ts.endswith("-00:00")
    
    @router.get("/{unique_id}")
    async def get_log_by_id(unique_id: str):
        success, data, time_elapsed = model.fetch_by_unique_id(unique_id=unique_id)
        data_dicts = [asdict(d) for d in data] if success else data
        if not success:
            return JSONResponse(status_code=500, content={"message": data_dicts,"time_elapsed":time_elapsed})
        return JSONResponse(status_code=200, content={"data": [vars(d) for d in data],"time_elapsed":time_elapsed})
    @router.post("/")
    async def add_log(request: dict):
        # All checks
        required_fileds = ["log_id", "text", "metadata"]
        for field in required_fileds:
            if field not in request:
                return JSONResponse(status_code=400, content={"message": f"Missing field: {field}"})
        if len(request["text"]) > MAX_PROMPT_CHARS:
            return JSONResponse(status_code=400, content={"message": f"Text exceeds maximum length of {MAX_PROMPT_CHARS} characters."})
        if not isinstance(request["metadata"], dict):
            return JSONResponse(status_code=400, content={"message": "Metadata must be a dictionary."})
        if request["metadata"] is None or len(request["metadata"]) == 0:
            return JSONResponse(status_code=400, content={"message": "Metadata cannot be empty."})
        meta_required_fields = ["user_id", "timestamp"]
        for field in meta_required_fields:
            if field not in request["metadata"]:
                return JSONResponse(
                    status_code=400,
                    content={"message": f"Missing metadata field: {field}"}
                )
        
        if not is_utc_string(request["metadata"]["timestamp"]):
            return JSONResponse(
                status_code=400,
                content={"message": "Timestamp must be in UTC format (e.g., ending with 'Z' or '+00:00')."}
            )
        success,message,time_elapsed = model.add_data(
            unique_id=request["log_id"],
            text=request["text"],
            metadata=request["metadata"]
        )
        if not success:
            return JSONResponse(status_code=500, content={"message": message,"time_elapsed":time_elapsed})
        return JSONResponse(status_code=200, content={"message": message,"time_elapsed":time_elapsed})

    @router.delete("/{unique_id}")   
    async def delete_logs(unique_id: str):
        success, message,time_elapsed = model.delete_data(unique_id=unique_id)
        if not success:
            return JSONResponse(status_code=500, content={"message": message,"time_elapsed":time_elapsed})
        return JSONResponse(status_code=200, content={"message": message, "time_elapsed":time_elapsed})
    
    @router.patch("/")
    async def update_log(request: dict):
        required_fileds = ["log_id"]
        for field in required_fileds:
            if field not in request:
                return JSONResponse(status_code=400, content={"message": f"Missing field: {field}"})
        if "text" not in request and "metadata" not in request:
            return JSONResponse(status_code=400, content={"message": "At least one of 'text' or 'metadata' must be provided for update."})

        if "text" in request and len(request["text"]) > MAX_PROMPT_CHARS:
            return JSONResponse(status_code=400, content={"message": f"Text exceeds maximum length of {MAX_PROMPT_CHARS} characters."})
        if "metadata" in request and not isinstance(request["metadata"], dict):
            return JSONResponse(status_code=400, content={"message": "Metadata must be a dictionary."})
        
        _,data,_ = model.fetch_by_unique_id(unique_id=request["log_id"])
        if len(data or []) == 0:
            return JSONResponse(status_code=404, content={"message": "Log entry not found."})
        success, message,time_elsapsed = model.update_data(
            unique_id=request["log_id"],
            text=request.get("text",None),
            metadata=request.get("metadata",None)
        )
        if not success:
            return JSONResponse(status_code=500, content={"message": message,"time_elapsed":time_elsapsed})
        return JSONResponse(status_code=200, content={"message": message,"time_elapsed":time_elsapsed})
    return router