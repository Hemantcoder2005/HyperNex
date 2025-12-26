from fastapi import APIRouter
from pydantic import BaseModel
from fastapi.responses import JSONResponse 
class EmotionRequest(BaseModel):
    text: str
    num_emotions: int = 5  

def create_Emotions_router(model):
    router = APIRouter()
    @router.get("/")
    async def get_emotions():
        return JSONResponse(content={"emotions": model.emotions}, status_code=200)
    @router.post("/predict")
    async def predict_emotion(request: EmotionRequest):
        data = model.predict(request.text)
        num_emotions = request.num_emotions if hasattr(request, 'num_emotions') else 5
        if num_emotions < 1 or num_emotions > len(model.emotions):
            return JSONResponse(content={"error": "num_emotions must be between 1 and 27."}, status_code=400)
        if data is None:
            return JSONResponse(content={"error": "Model not loaded or prediction failed."}, status_code=500)
        data =data[0]

        sorted_emotions = sorted(data, key=lambda x: x['score'], reverse=True)[:num_emotions]
        return JSONResponse(content={"data": sorted_emotions}, status_code=200)
    return router