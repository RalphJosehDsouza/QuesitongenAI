from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class EvaluateSingleRequest(BaseModel):
    question: str
    student_answer: str
    model_answer: str
    question_type: str = "descriptive"


class EvaluateSingleResponse(BaseModel):
    score: int
    max_score: int
    percentage: float
    grade: str
    feedback: str
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    key_concepts_covered: List[str]
    key_concepts_missing: List[str]
    detailed_analysis: str


class EvaluateRequest(BaseModel):
    questions: List[Dict[str, Any]]  # Question objects from generator
    student_answers: List[str]


class QuestionEvaluation(BaseModel):
    question_number: int
    score: int
    max_score: int
    percentage: float
    grade: str
    feedback: str
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    key_concepts_covered: List[str]
    key_concepts_missing: List[str]
    detailed_analysis: str


class EvaluateResponse(BaseModel):
    overall_score: int
    overall_max_score: int
    overall_percentage: float
    overall_grade: str
    question_evaluations: List[QuestionEvaluation]
    summary: str


class GenerateQuestionSetsRequest(BaseModel):
    subject: str
    topics: List[str]
    difficulty_levels: List[str]
    num_sets: int = 3


class QuestionSet(BaseModel):
    set_title: str
    description: str
    questions: List[Dict[str, Any]]
    learning_objectives: List[str]


class GenerateQuestionSetsResponse(BaseModel):
    question_sets: List[QuestionSet]


# ── Legacy schemas (used by the frontend's EvaluatorPage) ──────────────────────

class AnswerSubmission(BaseModel):
    question_number: int
    question_text: str
    marks: int
    length_category: str
    model_answer: str
    student_answer: str


class AnswerFeedback(BaseModel):
    question_number: int
    marks_awarded: float
    max_marks: int
    percentage: float
    missing_concepts: List[str]
    feedback: str
    length_warning: Optional[str] = None
    improvement_tips: str


class LegacyEvaluateRequest(BaseModel):
    """Request schema matching what the frontend sends."""
    submissions: List[AnswerSubmission]


class LegacyEvaluateResponse(BaseModel):
    total_marks_awarded: float
    total_max_marks: int
    overall_percentage: float
    performance_level: str
    feedbacks: List[AnswerFeedback]
    summary: str
