from pydantic import BaseModel
from typing import List


class AnalyseRequest(BaseModel):
    paper_text: str
    subject: str
    total_marks: int
    duration_minutes: int


class QuestionInsight(BaseModel):
    question_number: int
    detected_text: str
    conceptual_difficulty: str
    bloom_level: str
    length_category: str
    marks: int
    estimated_time_minutes: int
    mismatch_warnings: List[str]


class AnalyseResponse(BaseModel):
    overall_difficulty: str
    bloom_distribution: dict
    length_distribution: dict
    time_vs_marks_mismatch: bool
    student_readiness_report: str
    question_insights: List[QuestionInsight]
    recommendations: List[str]
