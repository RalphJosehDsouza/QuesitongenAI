"""
Evaluation Service - Answer Evaluation using Gemini API

This service evaluates student answers against model answers using AI.
Supports both the new (split questions/answers) and legacy (combined submissions) formats.
"""

import json
import random
import re
from io import BytesIO
from typing import Dict, List
from pypdf import PdfReader
from pptx import Presentation
from app.services.llm_service import call_llm
from app.schemas.evaluator import AnswerSubmission


def parse_questions_from_pdf(pdf_bytes: bytes, filename: str) -> dict:
    """Parse a question paper PDF and return structured questions with model answers.

    Uses the LLM to intelligently extract questions, marks, length categories,
    and generate model answers for each question.
    """
    paper_text = extract_text_from_file_bytes(pdf_bytes, filename)

    if not paper_text or len(paper_text.strip()) < 20:
        raise ValueError("Could not extract meaningful text from the PDF. The file may be scanned or empty.")

    # Try LLM-based parsing first for best results
    system_prompt = """You are an expert at parsing academic question papers.
Extract every question from the given paper text. For each question, determine:
- The question number
- The full question text
- The marks allocated (look for [X marks] patterns; default to 5 if not found)
- The length category: Short (1-3 lines expected), Medium (5-8 lines), or Long (essay/derivation)
- A concise model answer that covers the key concepts

ALWAYS respond with valid JSON only. Extract ALL questions — do not skip any."""

    user_prompt = f"""Parse this question paper and extract all questions:

PAPER TEXT:
{paper_text}

Return ONLY this JSON:
{{
  "paper_title": "detected paper title or 'Uploaded Question Paper'",
  "questions": [
    {{
      "question_number": 1,
      "question_text": "full question text",
      "marks": 5,
      "length_category": "Short|Medium|Long",
      "model_answer": "concise but complete model answer"
    }}
  ]
}}"""

    try:
        raw = call_llm(system_prompt, user_prompt, max_tokens=8000)
        if raw:
            clean = raw.strip().removeprefix("```json").removesuffix("```").strip()
            parsed = json.loads(clean)
            questions = parsed.get("questions", [])
            if questions:
                return {
                    "paper_title": parsed.get("paper_title", "Uploaded Question Paper"),
                    "questions": questions,
                    "source": "llm",
                    "raw_text_preview": paper_text[:500],
                }
    except Exception as e:
        print(f"LLM parsing failed, falling back to regex: {e}")

    # Fallback: regex-based parsing
    questions = parse_question_paper_text(paper_text)

    if not questions:
        # Last resort: split by lines that look like questions
        raise ValueError(
            "Could not parse any questions from the PDF. "
            "Make sure the paper has numbered questions (e.g. Q.1, Q1, Question 1)."
        )

    fallback_questions = []
    for q in questions:
        marks = q.get("marks", 5) or 5
        text = q.get("text", "").strip()
        word_count = len(text.split())
        if word_count < 15:
            length_cat = "Short"
        elif word_count < 40:
            length_cat = "Medium"
        else:
            length_cat = "Long"

        fallback_questions.append({
            "question_number": q["number"],
            "question_text": text,
            "marks": marks,
            "length_category": length_cat,
            "model_answer": "",  # No model answer in regex fallback
        })

    return {
        "paper_title": "Uploaded Question Paper",
        "questions": fallback_questions,
        "source": "regex",
        "raw_text_preview": paper_text[:500],
    }


def extract_text_from_pdf_bytes(data: bytes) -> str:
    """Extract text from a PDF file in memory."""
    reader = PdfReader(BytesIO(data))
    text = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        text.append(page_text)
    return "\n".join(text).strip()


def extract_text_from_pptx_bytes(data: bytes) -> str:
    """Extract text from a PowerPoint (.pptx) file in memory."""
    presentation = Presentation(BytesIO(data))
    text = []
    for slide in presentation.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text.append(shape.text)
            elif shape.shape_type == 19 and shape.has_table:  # TABLE shape
                for row in shape.table.rows:
                    for cell in row.cells:
                        text.append(cell.text)
    return "\n".join(line for line in text if line).strip()


def extract_text_from_file_bytes(data: bytes, filename: str) -> str:
    """Extract text from a PDF or PPTX file based on filename."""
    if filename.lower().endswith(".pptx"):
        return extract_text_from_pptx_bytes(data)
    return extract_text_from_pdf_bytes(data)


def parse_question_paper_text(text: str) -> List[Dict]:
    """Parse questions and marks from paper text.
    
    Handles multiple common formats:
      - Q.1, Q1, Question 1, 1., 1)
      - a), b), c), d)  (sub-question style, common in Indian university papers)
      - i), ii), iii)   (roman numeral sub-parts)
    """
    questions = []
    lines = text.splitlines()

    # ── Strategy 1: Try Q.1 / 1. / Question 1 style first ──
    current = {"number": None, "text": "", "marks": 0}
    q_pattern = re.compile(
        r'^(?:[Qq](?:uestion)?\.?\s*)(\d{1,2})[.)\s]+(.*)$'
        r'|'
        r'^(\d{1,2})[.)]\s+(.+)$'
    )

    for line in lines:
        line = line.strip()
        if not line:
            continue
        m = q_pattern.match(line)
        if m:
            q_num = int(m.group(1) or m.group(3))
            q_text = (m.group(2) or m.group(4) or "").strip()
            if current["number"] is not None:
                questions.append(current)
            current = {"number": q_num, "text": q_text, "marks": 0}
            marks_match = re.search(r'[\[\(](\d+)\s*marks?[\]\)]', q_text, re.IGNORECASE)
            if marks_match:
                current["marks"] = int(marks_match.group(1))
                current["text"] = re.sub(r'[\[\(]\d+\s*marks?[\]\)]', '', current["text"], flags=re.IGNORECASE).strip()
            continue
        if current["number"] is not None:
            marks_match = re.search(r'[\[\(](\d+)\s*marks?[\]\)]', line, re.IGNORECASE)
            if marks_match:
                current["marks"] = int(marks_match.group(1))
                line = re.sub(r'[\[\(]\d+\s*marks?[\]\)]', '', line, flags=re.IGNORECASE).strip()
            if line:
                current["text"] += (" " if current["text"] else "") + line
    if current["number"] is not None:
        questions.append(current)

    if questions:
        return [q for q in questions if q["number"] is not None]

    # ── Strategy 2: a), b), c), d) sub-question style ──
    # This PDF format has no top-level numbering; each a)/b)/c)/d) is a question
    sub_pattern = re.compile(r'^([a-d])\)\s+(.+)$', re.IGNORECASE)
    q_counter = 0
    current = {"number": None, "text": "", "marks": 0}

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Skip roman-numeral sub-parts (i), ii)) — fold them into parent
        if re.match(r'^[iv]+\)\s+', line, re.IGNORECASE):
            if current["number"] is not None:
                current["text"] += " " + line
            continue

        m = sub_pattern.match(line)
        if m:
            if current["number"] is not None:
                questions.append(current)
            q_counter += 1
            q_text = m.group(2).strip()
            current = {"number": q_counter, "text": q_text, "marks": 5}
            marks_match = re.search(r'[\[\(](\d+)\s*marks?[\]\)]', q_text, re.IGNORECASE)
            if marks_match:
                current["marks"] = int(marks_match.group(1))
                current["text"] = re.sub(r'[\[\(]\d+\s*marks?[\]\)]', '', current["text"], flags=re.IGNORECASE).strip()
            continue

        if current["number"] is not None:
            # Continuation line for current question
            if len(line) > 10 and not line.startswith("Inline"):
                current["text"] += " " + line

    if current["number"] is not None:
        questions.append(current)

    if questions:
        return [q for q in questions if q["number"] is not None]

    # ── Strategy 3: Last resort — split by sentences that look like questions ──
    sentences = re.split(r'(?<=[.?])\s+', text)
    q_counter = 0
    for sent in sentences:
        sent = sent.strip()
        if len(sent) > 30 and ('?' in sent or sent.lower().startswith(('explain', 'describe', 'discuss', 'define', 'compare', 'differentiate', 'what', 'how', 'why', 'calculate', 'derive', 'write'))):
            q_counter += 1
            questions.append({"number": q_counter, "text": sent, "marks": 5})

    return [q for q in questions if q["number"] is not None]


def parse_answer_sheet_text(text: str) -> Dict[int, str]:
    """Parse student answers from answer sheet text."""
    answers = {}
    lines = text.splitlines()
    current_number = None
    current_text = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        q_match = re.match(r'^(?:[Qq](?:uestion)?\s*)?(\d{1,2})[.)]?\s*(.*)$', stripped)
        if q_match and not re.match(r'^(?:Answer|Ans|A[:\-])', stripped, re.IGNORECASE):
            if current_number is not None:
                answers[current_number] = " ".join(current_text).strip()
            current_number = int(q_match.group(1))
            current_text = [q_match.group(2).strip()] if q_match.group(2).strip() else []
            continue

        if current_number is not None:
            if re.match(r'^(?:Answer|Ans|A[:\-])', stripped, re.IGNORECASE):
                stripped = re.sub(r'^(?:Answer|Ans|A[:\-])\s*[:\-]?\s*', '', stripped, flags=re.IGNORECASE)
            current_text.append(stripped)

    if current_number is not None:
        answers[current_number] = " ".join(current_text).strip()

    return answers


def evaluate_answer_without_model(question: str, student_answer: str, max_score: int, length_category: str) -> Dict:
    """Evaluate a student answer when a model answer is not available."""
    system_prompt = """You are an expert academic evaluator.
Evaluate the student's answer using the question only. Determine correctness, completeness, and whether the response covers expected concepts.
Provide feedback clearly and return ONLY valid JSON."""

    user_prompt = f"""QUESTION: {question}

STUDENT ANSWER: {student_answer}

MAX SCORE: {max_score}
LENGTH CATEGORY: {length_category}

Return ONLY this JSON:
{{
  "marks_awarded": number,
  "percentage": number,
  "missing_concepts": ["string"],
  "feedback": "string",
  "length_warning": "string|null",
  "improvement_tips": "string"
}}"""

    try:
        raw = call_llm(system_prompt, user_prompt, max_tokens=1000)
        if raw:
            clean = raw.strip().removeprefix("```json").removesuffix("```").strip()
            parsed = json.loads(clean)
            return {
                "marks_awarded": min(max_score, max(0, float(parsed.get("marks_awarded", 0)))),
                "percentage": float(parsed.get("percentage", 0)),
                "missing_concepts": parsed.get("missing_concepts", []),
                "feedback": parsed.get("feedback", ""),
                "length_warning": parsed.get("length_warning"),
                "improvement_tips": parsed.get("improvement_tips", ""),
            }
    except Exception as e:
        print(f"Evaluation API failed for answer-only grading: {e}")

    # Fallback scoring if LLM is unavailable
    student_len = len(student_answer.split())
    penalty = 0
    length_warning = None
    if length_category == "Short":
        if student_len > 120:
            length_warning = "Over-explained for a Short question"
            penalty = 0.2
        elif student_len < 15:
            length_warning = "Under-explained for a Short question"
            penalty = 0.3
    elif length_category == "Long":
        if student_len < 70:
            length_warning = "Under-explained for a Long question"
            penalty = 0.4
    else:
        if student_len < 35:
            length_warning = "Under-explained for a Medium question"
            penalty = 0.25

    awarded = max(0, min(max_score, (student_len / max_score) * (1 - penalty) * 10))
    awarded = round(awarded * 2) / 2
    return {
        "marks_awarded": awarded,
        "percentage": round((awarded / max_score) * 100, 1) if max_score > 0 else 0,
        "missing_concepts": ["Explain key concepts more clearly"],
        "feedback": "This response has been evaluated using heuristic rules because no model answer was available.",
        "length_warning": length_warning,
        "improvement_tips": "Add more detail and relevant concepts where needed.",
    }


def evaluate_pdf_submission(question_pdf: bytes, question_filename: str, answer_pdf: bytes, answer_filename: str) -> Dict:
    """Evaluate a question paper and answer sheet from uploaded files."""
    paper_text = extract_text_from_file_bytes(question_pdf, question_filename)
    answer_text = extract_text_from_file_bytes(answer_pdf, answer_filename)
    questions = parse_question_paper_text(paper_text)
    answers = parse_answer_sheet_text(answer_text)

    if not questions:
        raise ValueError("Could not parse any questions from the question paper PDF.")
    if not answers:
        raise ValueError("Could not parse any answers from the answer sheet PDF.")

    feedbacks = []
    total_marks = 0
    total_max = 0

    for q in questions:
        q_num = q["number"]
        student_answer = answers.get(q_num, "")
        max_m = q.get("marks", 5) or 5
        length_category = "Medium"
        if len(student_answer.split()) < 25:
            length_category = "Short"
        elif len(student_answer.split()) > 80:
            length_category = "Long"

        graded = evaluate_answer_without_model(q["text"], student_answer, max_m, length_category)

        feedbacks.append({
            "question_number": q_num,
            "marks_awarded": graded["marks_awarded"],
            "max_marks": max_m,
            "percentage": graded["percentage"],
            "missing_concepts": graded["missing_concepts"],
            "feedback": graded["feedback"],
            "length_warning": graded["length_warning"],
            "improvement_tips": graded["improvement_tips"],
        })
        total_marks += graded["marks_awarded"]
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
        "summary": f"PDF-based evaluation complete. Overall performance: {level} ({overall_pct}%).",
    }


def evaluate_answer(question: str, student_answer: str, model_answer: str, question_type: str = "descriptive") -> Dict:
    """
    Evaluate a student's answer using Gemini API.
    
    Args:
        question: The question text
        student_answer: The student's submitted answer
        model_answer: The correct/model answer
        question_type: Type of question (mcq, short, long, descriptive)
    
    Returns:
        Dict containing evaluation results
    """
    
    system_prompt = """You are an expert educator evaluating student answers. Provide detailed, constructive feedback.

For each evaluation, analyze:
1. Content accuracy (0-100%)
2. Completeness of answer
3. Understanding demonstrated
4. Key concepts covered
5. Any misconceptions or errors
6. Suggestions for improvement

Be encouraging while being honest about shortcomings. Provide specific feedback that helps learning."""

    user_prompt = f"""Please evaluate this student answer:

QUESTION: {question}

QUESTION TYPE: {question_type}

MODEL ANSWER: {model_answer}

STUDENT ANSWER: {student_answer}

Provide your evaluation in this exact JSON format:
{{
  "score": 85,
  "max_score": 100,
  "percentage": 85.0,
  "grade": "B+",
  "feedback": "Detailed feedback text here...",
  "strengths": ["Strength 1", "Strength 2"],
  "weaknesses": ["Weakness 1", "Weakness 2"],
  "suggestions": ["Suggestion 1", "Suggestion 2"],
  "key_concepts_covered": ["Concept 1", "Concept 2"],
  "key_concepts_missing": ["Missing Concept 1"],
  "detailed_analysis": "Comprehensive analysis text..."
}}

Return ONLY the JSON object, no additional text."""

    try:
        raw = call_llm(system_prompt, user_prompt, max_tokens=2000)
        if raw:
            clean = raw.strip().removeprefix("```json").removesuffix("```").strip()
            result = json.loads(clean)
            return result
    except Exception as e:
        print(f"Evaluation API failed: {e}")
    
    # Fallback evaluation
    return fallback_evaluation(question, student_answer, model_answer, question_type)


def evaluate_paper_answers(questions: List[Dict], student_answers: List[str]) -> Dict:
    """
    Evaluate multiple answers for a complete question paper.
    
    Args:
        questions: List of question dictionaries
        student_answers: List of student answers (same order as questions)
    
    Returns:
        Dict containing overall evaluation results
    """
    
    if len(questions) != len(student_answers):
        raise ValueError("Number of questions and answers must match")
    
    evaluations = []
    total_score = 0
    total_max_score = 0
    
    for i, (question, student_answer) in enumerate(zip(questions, student_answers)):
        q_data = question
        model_answer = q_data.get('model_answer', '')
        question_type = q_data.get('question_type', 'descriptive')
        
        evaluation = evaluate_answer(
            q_data['question_text'],
            student_answer,
            model_answer,
            question_type
        )
        
        evaluation['question_number'] = i + 1
        evaluations.append(evaluation)
        
        total_score += evaluation.get('score', 0)
        total_max_score += evaluation.get('max_score', 100)
    
    overall_percentage = (total_score / total_max_score * 100) if total_max_score > 0 else 0
    
    # Calculate overall grade
    overall_grade = calculate_overall_grade(overall_percentage)
    
    return {
        "overall_score": total_score,
        "overall_max_score": total_max_score,
        "overall_percentage": round(overall_percentage, 1),
        "overall_grade": overall_grade,
        "question_evaluations": evaluations,
        "summary": generate_evaluation_summary(evaluations)
    }


# ── Legacy evaluation (used by the frontend's EvaluatorPage) ────────────────────

def evaluate_submissions(submissions: list) -> Dict:
    """
    Evaluate student answers in the legacy submissions format.
    This is what the frontend EvaluatorPage sends:
      { submissions: [ { question_number, question_text, marks, length_category, model_answer, student_answer } ] }
    
    Returns a LegacyEvaluateResponse-shaped dict.
    """
    feedbacks = []
    total_marks = 0
    total_max = 0

    for sub in submissions:
        max_m = sub.marks
        student_answer = sub.student_answer
        model_answer = sub.model_answer
        question_text = sub.question_text
        length_category = sub.length_category

        # Try AI evaluation first
        system_prompt = """You are an expert academic evaluator with deep knowledge of length-aware answer grading.

CRITICAL RULES:
- Short questions (1-3 lines): penalise over-writing; brevity is correct
- Medium questions (5-8 lines): balanced explanation expected
- Long questions (essay/derivation): penalise under-explanation heavily

Award fractional marks (e.g. 3.5). Be strict but fair.

ALWAYS respond with valid JSON only."""

        user_prompt = f"""Evaluate this student answer:

Question [{max_m} marks] [{length_category}]: {question_text}
Model Answer: {model_answer}
Student Answer: {student_answer}

Return ONLY this JSON:
{{
  "marks_awarded": number,
  "percentage": number,
  "missing_concepts": ["string"],
  "feedback": "string",
  "length_warning": "Over-explained for a Short question" | "Under-explained for a Long question" | null,
  "improvement_tips": "string"
}}"""

        awarded = None
        try:
            raw = call_llm(system_prompt, user_prompt, max_tokens=1500)
            if raw:
                clean = raw.strip().removeprefix("```json").removesuffix("```").strip()
                parsed = json.loads(clean)
                awarded = parsed.get("marks_awarded", None)
                if awarded is not None:
                    feedbacks.append({
                        "question_number": sub.question_number,
                        "marks_awarded": min(max_m, max(0, float(awarded))),
                        "max_marks": max_m,
                        "percentage": round(min(100, max(0, float(parsed.get("percentage", (awarded / max_m) * 100)))), 1),
                        "missing_concepts": parsed.get("missing_concepts", [])[:5],
                        "feedback": parsed.get("feedback", ""),
                        "length_warning": parsed.get("length_warning"),
                        "improvement_tips": parsed.get("improvement_tips", ""),
                    })
                    total_marks += min(max_m, max(0, float(awarded)))
                    total_max += max_m
                    continue
        except Exception:
            pass

        # ── Fallback: keyword-matching evaluation ──
        student_words = set(student_answer.lower().split())
        model_words = set(model_answer.lower().split())

        common_words = student_words.intersection(model_words)
        coverage = len(common_words) / len(model_words) if model_words else 0

        # Length-aware scoring
        student_len = len(student_answer.split())
        model_len = len(model_answer.split())
        penalty = 0
        length_warning = None

        if length_category == "Short":
            if student_len > model_len * 1.5:
                length_warning = "Over-explained for a Short question"
                penalty = 0.2
            elif student_len < model_len * 0.3:
                length_warning = "Under-explained for a Short question"
                penalty = 0.3
        elif length_category == "Long":
            if student_len < model_len * 0.5:
                length_warning = "Under-explained for a Long question"
                penalty = 0.4
        else:
            if student_len < model_len * 0.4:
                length_warning = "Under-explained for a Medium question"
                penalty = 0.25

        base_score = coverage * max_m
        awarded = max(0, min(max_m, base_score * (1 - penalty)))
        awarded = round(awarded * 2) / 2  # Round to nearest 0.5

        # Determine missing concepts
        missing = []
        model_concepts = model_answer.lower().split()[:10]
        for concept in model_concepts:
            if len(concept) > 5 and concept not in student_answer.lower():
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
            "percentage": round((awarded / max_m) * 100, 1) if max_m > 0 else 0,
            "missing_concepts": missing,
            "feedback": feedback,
            "length_warning": length_warning,
            "improvement_tips": tips,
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
        "summary": f"Overall performance: {level} ({overall_pct}%). Total marks: {total_marks:.1f}/{total_max}. Focus on addressing the missing concepts identified in each question for better results.",
    }


# ── Shared helpers ───────────────────────────────────────────────────────────────

def calculate_overall_grade(percentage: float) -> str:
    """Calculate letter grade from percentage."""
    if percentage >= 90:
        return "A+"
    elif percentage >= 85:
        return "A"
    elif percentage >= 80:
        return "A-"
    elif percentage >= 75:
        return "B+"
    elif percentage >= 70:
        return "B"
    elif percentage >= 65:
        return "B-"
    elif percentage >= 60:
        return "C+"
    elif percentage >= 55:
        return "C"
    elif percentage >= 50:
        return "C-"
    else:
        return "F"


def generate_evaluation_summary(evaluations: List[Dict]) -> str:
    """Generate a summary of the evaluation results."""
    
    total_questions = len(evaluations)
    scores = [e.get('score', 0) for e in evaluations]
    avg_score = sum(scores) / len(scores) if scores else 0
    
    # Count strengths and weaknesses
    all_strengths = []
    all_weaknesses = []
    
    for e in evaluations:
        all_strengths.extend(e.get('strengths', []))
        all_weaknesses.extend(e.get('weaknesses', []))
    
    # Find most common issues
    common_strengths = get_most_common(all_strengths, 3)
    common_weaknesses = get_most_common(all_weaknesses, 3)
    
    summary = f"""Evaluation Summary for {total_questions} questions:

Average Score: {avg_score:.1f}/100 ({calculate_overall_grade(avg_score * 100 / 100)})

Common Strengths:
{chr(10).join(f"• {s}" for s in common_strengths)}

Areas for Improvement:
{chr(10).join(f"• {w}" for w in common_weaknesses)}

Overall Performance: {'Excellent' if avg_score >= 85 else 'Good' if avg_score >= 70 else 'Needs Improvement'}"""

    return summary


def get_most_common(items: List[str], n: int) -> List[str]:
    """Get the most common items from a list."""
    if not items:
        return ["None identified"]
    
    from collections import Counter
    counter = Counter(items)
    return [item for item, _ in counter.most_common(n)]


def fallback_evaluation(question: str, student_answer: str, model_answer: str, question_type: str) -> Dict:
    """Fallback evaluation when API is unavailable."""
    
    # Simple keyword matching evaluation
    student_words = set(student_answer.lower().split())
    model_words = set(model_answer.lower().split())
    
    # Calculate overlap
    common_words = student_words.intersection(model_words)
    coverage = len(common_words) / len(model_words) if model_words else 0
    
    score = min(100, int(coverage * 100))
    percentage = score
    
    # Basic grade calculation
    if score >= 90:
        grade = "A+"
    elif score >= 80:
        grade = "A"
    elif score >= 70:
        grade = "B+"
    elif score >= 60:
        grade = "B"
    elif score >= 50:
        grade = "C"
    else:
        grade = "F"
    
    return {
        "score": score,
        "max_score": 100,
        "percentage": percentage,
        "grade": grade,
        "feedback": f"Basic evaluation based on keyword matching. Coverage: {coverage:.1%}",
        "strengths": ["Answer submitted"] if student_answer.strip() else [],
        "weaknesses": ["Limited content"] if coverage < 0.5 else [],
        "suggestions": ["Provide more detailed explanations", "Include key concepts"],
        "key_concepts_covered": list(common_words)[:5],
        "key_concepts_missing": list(model_words - common_words)[:5],
        "detailed_analysis": f"Student answer covers approximately {coverage:.1%} of the key concepts from the model answer."
    }


def generate_question_sets(subject: str, topics: List[str], difficulty_levels: List[str], num_sets: int = 3) -> List[Dict]:
    """
    Generate multiple question sets for practice.
    
    Args:
        subject: Subject name
        topics: List of topics to cover
        difficulty_levels: List of difficulty levels to include
        num_sets: Number of question sets to generate
    
    Returns:
        List of question set dictionaries
    """
    
    system_prompt = """You are an expert educator creating practice question sets.

Generate focused question sets that help students practice and master specific topics.
Each set should have 5-8 questions covering different aspects of the topics."""

    question_sets = []
    
    for i in range(num_sets):
        user_prompt = f"""Create a practice question set #{i+1} for:

Subject: {subject}
Topics: {', '.join(topics)}
Difficulty Levels: {', '.join(difficulty_levels)}
Number of Questions: {random.randint(5, 8)}

Return ONLY this JSON format:
{{
  "set_title": "Practice Set {i+1}: [Topic Focus]",
  "description": "Brief description of what this set covers",
  "questions": [
    {{
      "question_text": "Question here",
      "difficulty": "Easy|Medium|Hard",
      "estimated_time": 10,
      "model_answer": "Brief answer"
    }}
  ],
  "learning_objectives": ["Objective 1", "Objective 2"]
}}"""

        try:
            raw = call_llm(system_prompt, user_prompt, max_tokens=3000)
            if raw:
                clean = raw.strip().removeprefix("```json").removesuffix("```").strip()
                question_set = json.loads(clean)
                question_sets.append(question_set)
                continue
        except Exception as e:
            print(f"Failed to generate question set {i+1}: {e}")
        
        # ── Mock fallback for question sets ──
        question_sets.append(_generate_mock_question_set(subject, topics, difficulty_levels, i + 1))
    
    return question_sets


def _generate_mock_question_set(subject: str, topics: List[str], difficulty_levels: List[str], set_num: int) -> Dict:
    """Generate a mock question set when API is unavailable."""
    
    mock_templates = {
        "Easy": [
            "Define {topic} and list its key characteristics.",
            "What is {topic}? Give two examples.",
            "State the basic principle behind {topic}.",
        ],
        "Medium": [
            "Explain the working of {topic} with a suitable diagram.",
            "Compare and contrast different approaches to {topic}.",
            "Describe the advantages and disadvantages of {topic}.",
        ],
        "Hard": [
            "Analyze the impact of {topic} on modern applications. Provide a critical evaluation.",
            "Design a solution using {topic} for the given problem scenario.",
            "Evaluate the trade-offs involved in implementing {topic} at scale.",
        ],
    }
    
    questions = []
    for idx in range(random.randint(5, 7)):
        diff = random.choice(difficulty_levels) if difficulty_levels else "Medium"
        topic = random.choice(topics) if topics else subject
        templates = mock_templates.get(diff, mock_templates["Medium"])
        text = random.choice(templates).format(topic=topic)
        questions.append({
            "question_text": text,
            "difficulty": diff,
            "estimated_time": {"Easy": 5, "Medium": 10, "Hard": 15}.get(diff, 10),
            "model_answer": f"A comprehensive answer covering the key aspects of {topic}.",
        })
    
    return {
        "set_title": f"Practice Set {set_num}: {random.choice(topics) if topics else subject}",
        "description": f"Practice questions covering {', '.join(topics[:3])} at {', '.join(difficulty_levels[:2])} difficulty.",
        "questions": questions,
        "learning_objectives": [
            f"Understand core concepts of {topics[0] if topics else subject}",
            f"Apply knowledge of {topics[-1] if topics else subject} to solve problems",
            "Demonstrate analytical thinking",
        ],
    }