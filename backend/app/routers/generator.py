from fastapi import APIRouter, HTTPException
from app.schemas.generator import GenerateRequest, GenerateResponse
from app.services.generator_service import generate_paper

router = APIRouter()


@router.post("/generate", response_model=GenerateResponse)
async def generate(req: GenerateRequest):
    try:
        result = generate_paper(req)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
