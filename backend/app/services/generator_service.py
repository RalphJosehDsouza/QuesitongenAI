import json
import random
from app.services.llm_service import call_llm
from app.schemas.generator import GenerateRequest


SYSTEM = """You are an expert academic assessment designer with deep knowledge of Bloom's Taxonomy and pedagogy.

You generate high-quality, syllabus-aligned question papers and classify EVERY question on 4 axes:
1. conceptual: "Easy" | "Medium" | "Hard"
2. bloom_level: "Remember" | "Understand" | "Apply" | "Analyze" | "Evaluate" | "Create"
3. length_category: "Short" (1-3 lines) | "Medium" (5-8 lines) | "Long" (essay/derivation)
4. estimated_time_minutes: integer derived from length + cognitive complexity

KEY INSIGHT: A long-but-easy question ≠ short-but-hard question. Model both independently.

ALWAYS respond with valid JSON only. No explanation text outside JSON."""


def generate_paper(req: GenerateRequest) -> dict:
    """Generate a question paper.
    
    Priority chain:
      1. Gemini / Claude / OpenAI API
      2. Local trained ML models (model_service)
      3. Mock data generator
    """
    
    # ── 1. Try LLM API ──────────────────────────────────────────────────────
    system_prompt = """You are an expert academic assessment designer with deep knowledge of Bloom's Taxonomy and pedagogy.

You generate high-quality, syllabus-aligned question papers and classify EVERY question on 4 axes:
1. conceptual: "Easy" | "Medium" | "Hard"
2. bloom_level: "Remember" | "Understand" | "Apply" | "Analyze" | "Evaluate" | "Create"
3. length_category: "Short" (1-3 lines) | "Medium" (5-8 lines) | "Long" (essay/derivation)
4. estimated_time_minutes: integer derived from length + cognitive complexity

KEY INSIGHT: A long-but-easy question ≠ short-but-hard question. Model both independently.

Generate questions that are:
- Relevant to the specified topics and grade level
- Properly distributed across difficulty levels
- Balanced across Bloom's taxonomy levels
- Appropriate for the exam duration

ALWAYS respond with valid JSON only. No explanation text outside JSON."""

    user_prompt = f"""Generate a complete question paper with these specifications:

Subject: {req.subject}
Grade Level: {req.grade_level}
Topics: {', '.join(req.topics)}
Total Marks: {req.total_marks}
Duration: {req.exam_duration_minutes} minutes
Number of Questions: {req.num_questions}
Question Types: {[qt.value for qt in req.question_types]}
Difficulty Ratio: Easy {req.difficulty_ratio.easy}% / Medium {req.difficulty_ratio.medium}% / Hard {req.difficulty_ratio.hard}%

Requirements:
- Only create MU exam-style questions suitable for Maharishi University.
- Include application-based questions and scenario-driven problems.
- Avoid Class 10, Class 12, and postgraduate exam formats.

Return ONLY this JSON structure:
{{
  "paper_title": "string",
  "subject": "string",
  "total_marks": number,
  "duration_minutes": number,
  "questions": [
    {{
      "question_number": 1,
      "question_text": "string",
      "question_type": "mcq|short|long|descriptive",
      "marks": number,
      "difficulty": {{
        "conceptual": "Easy|Medium|Hard",
        "bloom_level": "Remember|Understand|Apply|Analyze|Evaluate|Create",
        "length_category": "Short|Medium|Long",
        "estimated_time_minutes": number
      }},
      "model_answer": "string",
      "key_concepts": ["string"]
    }}
  ],
  "analytics": {{
    "bloom_distribution": {{"Remember": 0, "Understand": 0, "Apply": 0, "Analyze": 0, "Evaluate": 0, "Create": 0}},
    "difficulty_distribution": {{"Easy": 0, "Medium": 0, "Hard": 0}},
    "length_distribution": {{"Short": 0, "Medium": 0, "Long": 0}},
    "total_estimated_time": number,
    "avg_difficulty_score": number
  }}
}}"""

    try:
        raw = call_llm(system_prompt, user_prompt, max_tokens=6000)
        if raw:
            clean = raw.strip().removeprefix("```json").removesuffix("```").strip()
            result = json.loads(clean)
            return result
    except Exception as e:
        print(f"LLM API failed: {e}")
    
    # ── 2. Try local trained ML models ───────────────────────────────────────
    try:
        from app.services.model_service import generate_paper_from_model
        result = generate_paper_from_model(
            subject=req.subject,
            grade_level=req.grade_level,
            topics=req.topics,
            total_marks=req.total_marks,
            exam_duration_minutes=req.exam_duration_minutes,
            num_questions=req.num_questions,
            question_types=[qt.value for qt in req.question_types],
            difficulty_ratio={
                "easy": req.difficulty_ratio.easy,
                "medium": req.difficulty_ratio.medium,
                "hard": req.difficulty_ratio.hard,
            },
        )
        print("[OK] Generated paper using local ML models")
        return result
    except Exception as e:
        print(f"Local model generation failed: {e}")
    
    # ── 3. Fallback to mock generation ───────────────────────────────────────
    print("[WARN] Using mock paper generation")
    return generate_mock_paper(req)


def generate_mock_paper(req: GenerateRequest) -> dict:
    """Generate a mock question paper when API is unavailable."""
    from app.services.llm_service import generate_mock_questions
    
    questions = generate_mock_questions(
        req.subject, 
        req.topics, 
        req.num_questions, 
        req.difficulty_ratio
    )
    
    # Calculate analytics
    bloom_dist = {"Remember": 0, "Understand": 0, "Apply": 0, "Analyze": 0, "Evaluate": 0, "Create": 0}
    diff_dist = {"Easy": 0, "Medium": 0, "Hard": 0}
    len_dist = {"Short": 0, "Medium": 0, "Long": 0}
    total_time = 0
    
    for q in questions:
        bloom_dist[q["difficulty"]["bloom_level"]] += 1
        diff_dist[q["difficulty"]["conceptual"]] += 1
        len_dist[q["difficulty"]["length_category"]] += 1
        total_time += q["difficulty"]["estimated_time_minutes"]
    
    # Calculate average difficulty score (1-3 scale)
    diff_score = (diff_dist["Easy"] * 1 + diff_dist["Medium"] * 2 + diff_dist["Hard"] * 3) / len(questions)
    
    return {
        "paper_title": f"{req.subject} - {req.grade_level} Assessment",
        "subject": req.subject,
        "total_marks": req.total_marks,
        "duration_minutes": req.exam_duration_minutes,
        "questions": questions,
        "analytics": {
            "bloom_distribution": bloom_dist,
            "difficulty_distribution": diff_dist,
            "length_distribution": len_dist,
            "total_estimated_time": total_time,
            "avg_difficulty_score": round(diff_score, 2)
        }
    }
