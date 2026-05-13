from fastapi import APIRouter, HTTPException, UploadFile, File
from app.schemas.evaluator import (
    EvaluateRequest,
    EvaluateResponse,
    EvaluateSingleRequest,
    EvaluateSingleResponse,
    GenerateQuestionSetsRequest,
    GenerateQuestionSetsResponse,
    LegacyEvaluateRequest,
    LegacyEvaluateResponse,
)
from app.services.evaluation_service import (
    evaluate_answer,
    evaluate_paper_answers,
    evaluate_submissions,
    evaluate_pdf_submission,
    generate_question_sets,
    parse_questions_from_pdf,
)

router = APIRouter()


@router.post("/evaluate", response_model=LegacyEvaluateResponse)
async def evaluate_legacy(req: LegacyEvaluateRequest):
    """Legacy evaluation endpoint — accepts {submissions: [...]} from the frontend."""
    try:
        result = evaluate_submissions(req.submissions)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/evaluate/single", response_model=EvaluateSingleResponse)
async def evaluate_single_answer(req: EvaluateSingleRequest):
    """Evaluate a single answer."""
    try:
        result = evaluate_answer(
            req.question,
            req.student_answer,
            req.model_answer,
            req.question_type
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/evaluate/paper", response_model=EvaluateResponse)
async def evaluate_paper(req: EvaluateRequest):
    """Evaluate multiple answers for a complete paper."""
    try:
        result = evaluate_paper_answers(req.questions, req.student_answers)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/evaluate/paper/upload", response_model=LegacyEvaluateResponse)
async def evaluate_paper_upload(
    question_paper: UploadFile = File(...),
    answer_sheet: UploadFile = File(...),
):
    try:
        question_bytes = await question_paper.read()
        answer_bytes = await answer_sheet.read()
        result = evaluate_pdf_submission(
            question_bytes,
            question_paper.filename,
            answer_bytes,
            answer_sheet.filename,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/evaluate/parse-pdf")
async def parse_pdf_questions(
    question_paper: UploadFile = File(...),
):
    """Parse a PDF question paper and return extracted questions.
    
    This endpoint extracts questions from the uploaded PDF using LLM,
    returning structured questions with marks, length categories, and
    model answers so the frontend can display them for answering.
    """
    try:
        pdf_bytes = await question_paper.read()
        result = parse_questions_from_pdf(pdf_bytes, question_paper.filename)
        return result
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate/sets", response_model=GenerateQuestionSetsResponse)
async def generate_question_sets_endpoint(req: GenerateQuestionSetsRequest):
    """Generate multiple question sets for practice."""
    try:
        result = generate_question_sets(
            req.subject,
            req.topics,
            req.difficulty_levels,
            req.num_sets
        )
        return {"question_sets": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
