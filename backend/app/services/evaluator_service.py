import json
import random
from app.services.llm_service import call_llm
from app.schemas.evaluator import EvaluateRequest


SYSTEM = """You are an expert academic evaluator with deep knowledge of length-aware answer grading.

CRITICAL RULES:
- Short questions (1-3 lines): penalise over-writing; brevity is correct
- Medium questions (5-8 lines): balanced explanation expected
- Long questions (essay/derivation): penalise under-explanation heavily

Award fractional marks (e.g. 3.5). Be strict but fair.

ALWAYS respond with valid JSON only."""


def evaluate_answers(req: EvaluateRequest) -> dict:
    """Evaluate student answers and return feedback."""
    
    # Try Claude API first
    subs_text = ""
    for i, s in enumerate(req.submissions, 1):
        subs_text += f"""
Q{i}. [{s.marks} marks] [{s.length_category}]
Question: {s.question_text}
Model Answer: {s.model_answer}
Student Answer: {s.student_answer}
---"""

    user_prompt = f"""Evaluate these student answers:

{subs_text}

Return ONLY this JSON:
{{
  "total_marks_awarded": number,
  "total_max_marks": number,
  "overall_percentage": number,
  "performance_level": "Excellent|Good|Average|Needs Improvement",
  "feedbacks": [
    {{
      "question_number": number,
      "marks_awarded": number,
      "max_marks": number,
      "percentage": number,
      "missing_concepts": ["string"],
      "feedback": "string",
      "length_warning": "Over-explained for a Short question" | "Under-explained for a Long question" | null,
      "improvement_tips": "string"
    }}
  ],
  "summary": "Overall performance summary paragraph"
}}"""

    try:
        raw = call_llm(SYSTEM, user_prompt, max_tokens=4096)
        if raw:
            clean = raw.strip().removeprefix("```json").removesuffix("```").strip()
            return json.loads(clean)
    except Exception:
        pass
    
    # Fallback: Generate mock evaluation
    feedbacks = []
    total_marks = 0
    total_max = 0
    
    for sub in req.submissions:
        max_m = sub.marks
        
        # Calculate marks based on answer length vs expected length
        student_len = len(sub.student_answer.split())
        model_len = len(sub.model_answer.split())
        
        # Length-aware scoring
        if sub.length_category == "Short":
            if student_len > model_len * 1.5:
                length_warning = "Over-explained for a Short question"
                penalty = 0.2
            elif student_len < model_len * 0.3:
                length_warning = "Under-explained for a Short question"
                penalty = 0.3
            else:
                length_warning = None
                penalty = 0
        elif sub.length_category == "Long":
            if student_len < model_len * 0.5:
                length_warning = "Under-explained for a Long question"
                penalty = 0.4
            else:
                length_warning = None
                penalty = 0
        else:
            if student_len < model_len * 0.4:
                length_warning = "Under-explained for a Medium question"
                penalty = 0.25
            else:
                length_warning = None
                penalty = 0
        
        # Content similarity (simplified)
        student_words = set(sub.student_answer.lower().split())
        model_words = set(sub.model_answer.lower().split())
        
        if model_words:
            overlap = len(student_words & model_words) / len(model_words)
        else:
            overlap = 0.5
        
        # Calculate marks
        base_score = overlap * max_m
        awarded = max(0, min(max_m, base_score * (1 - penalty)))
        awarded = round(awarded * 2) / 2  # Round to nearest 0.5
        
        # Determine missing concepts
        missing = []
        model_concepts = sub.model_answer.lower().split()[:10]
        for concept in model_concepts:
            if len(concept) > 5 and concept not in sub.student_answer.lower():
                missing.append(concept.capitalize())
        missing = missing[:3] if missing else ["Key terminology"]
        
        # Generate feedback
        if awarded >= max_m * 0.8:
            feedback = "Excellent answer! Well-structured and comprehensive."
            tips = "Continue practicing to maintain this level of understanding."
        elif awarded >= max_m * 0.6:
            feedback = "Good attempt with correct understanding of main concepts."
            tips = "Include more specific examples and expand on key points."
        elif awarded >= max_m * 0.4:
            feedback = "Partial understanding shown. Some key concepts are missing."
            tips = "Review the model answer and focus on the missing concepts."
        else:
            feedback = "Significant gaps in understanding. Please review the topic."
            tips = "Study the fundamentals again and practice similar questions."
        
        feedbacks.append({
            "question_number": sub.question_number,
            "marks_awarded": awarded,
            "max_marks": max_m,
            "percentage": round((awarded / max_m) * 100, 1),
            "missing_concepts": missing,
            "feedback": feedback,
            "length_warning": length_warning,
            "improvement_tips": tips
        })
        
        total_marks += awarded
        total_max += max_m
    
    overall_pct = round((total_marks / total_max) * 100, 1) if total_max > 0 else 0
    
    if overall_pct >= 80:
        level = "Excellent"
    elif overall_pct >= 60:
        level = "Good"
    elif overall_pct >= 40:
        level = "Average"
    else:
        level = "Needs Improvement"
    
    return {
        "total_marks_awarded": round(total_marks, 1),
        "total_max_marks": total_max,
        "overall_percentage": overall_pct,
        "performance_level": level,
        "feedbacks": feedbacks,
        "summary": f"Overall performance: {level} ({overall_pct}%). Total marks: {total_marks:.1f}/{total_max}. Focus on addressing the missing concepts identified in each question for better results."
    }
