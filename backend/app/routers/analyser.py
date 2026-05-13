from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from app.schemas.analyser import AnalyseRequest, AnalyseResponse
from app.services.analyser_service import analyse_paper, extract_text_from_file_bytes

router = APIRouter()


@router.post("/analyse", response_model=AnalyseResponse)
async def analyse(req: AnalyseRequest):
    try:
        result = analyse_paper(req)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyse/upload", response_model=AnalyseResponse)
async def analyse_upload(
    question_paper: UploadFile = File(...),
    subject: str = Form(...),
    total_marks: int = Form(...),
    duration_minutes: int = Form(...),
):
    try:
        pdf_bytes = await question_paper.read()
        paper_text = extract_text_from_file_bytes(pdf_bytes, question_paper.filename)
        req = AnalyseRequest(
            subject=subject,
            total_marks=total_marks,
            duration_minutes=duration_minutes,
            paper_text=paper_text,
        )
        result = analyse_paper(req)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
