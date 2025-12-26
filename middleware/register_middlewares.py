import os
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
load_dotenv()  
class MIDDLEWARES:
    def __init__(self, app: FastAPI):
        self.app = app
        self.auth_key = os.getenv("AUTH_KEY")
    def register_all(self):
        @self.app.middleware("http")
        async def check_api_key_for_api_routes(request: Request, call_next):
            if request.url.path.startswith("/api"):
                auth: str = request.headers.get("Authorization")
                if auth is None or not auth.startswith("Bearer "):
                    return JSONResponse(content={"error": "Missing or invalid API key"}, status_code=401)
                token = auth[len("Bearer "):]
                if token != self.auth_key:
                    return JSONResponse(content={"error": "Unauthorized"}, status_code=401)

            response = await call_next(request)
            return response
