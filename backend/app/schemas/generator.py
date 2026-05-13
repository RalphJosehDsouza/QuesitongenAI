from pydantic import BaseModel, Field
from typing import List, Literal
from enum import Enum


class QuestionType(str, Enum):
    mcq = "mcq"
    short = "short"
    long = "long"
    descriptive = "descriptive"


class DifficultyRatio(BaseModel):
    easy: int = Field(30, ge=0, le=100)
    medium: int = Field(50, ge=0, le=100)
    hard: int = Field(20, ge=0, le=100)


class GenerateRequest(BaseModel):
    subject: str
    topics: List[str]
    total_marks: int = Field(..., ge=10, le=200)
    exam_duration_minutes: int = Field(..., ge=30, le=300)
    question_types: List[QuestionType]
    difficulty_ratio: DifficultyRatio
    num_questions: int = Field(..., ge=5, le=50)
    grade_level: str


class DifficultyTag(BaseModel):
    conceptual: Literal["Easy", "Medium", "Hard"]
    bloom_level: Literal["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]
    length_category: Literal["Short", "Medium", "Long"]
    estimated_time_minutes: int


class Question(BaseModel):
    question_number: int
    question_text: str
    question_type: str
    marks: int
    difficulty: DifficultyTag
    model_answer: str
    key_concepts: List[str]


class GenerateResponse(BaseModel):
    paper_title: str
    subject: str
    total_marks: int
    duration_minutes: int
    questions: List[Question]
    analytics: dict
