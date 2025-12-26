

# home.py
from fastapi import Request, APIRouter
from fastapi.responses import JSONResponse

ping_router = APIRouter()
@ping_router.get("/ping")
def ping():
    mssg = {"ping": "pong"}
    return JSONResponse(content=mssg,status_code=200)