"""
Local Model Service - Uses trained ML models for question generation and classification

This service replaces the LLM API calls with local trained models.
- Difficulty classifier: Predicts if a question is Easy/Medium/Hard
- Bloom's classifier: Predicts Bloom's taxonomy level
- Question database: Pool of real exam questions for selection
"""

import os
import json
import random
from pathlib import Path
from typing import List, Dict, Optional
import joblib
import pandas as pd


# Model paths
MODEL_DIR = Path(__file__).parent.parent.parent.parent / "model" / "models"
DIFFICULTY_MODEL_PATH = MODEL_DIR / "difficulty_model.pkl"
BLOOM_MODEL_PATH = MODEL_DIR / "bloom_model.pkl"
QUESTIONS_DB_PATH = MODEL_DIR / "questions_database.json"

# Global model cache
_difficulty_model = None
_bloom_model = None
_questions_db = None


def load_models():
    """Load trained models on first use (lazy loading)."""
    global _difficulty_model, _bloom_model, _questions_db
    
    if _difficulty_model is None:
        if DIFFICULTY_MODEL_PATH.exists():
            _difficulty_model = joblib.load(DIFFICULTY_MODEL_PATH)
        else:
            raise RuntimeError(f"Difficulty model not found at {DIFFICULTY_MODEL_PATH}")
    
    if _bloom_model is None:
        if BLOOM_MODEL_PATH.exists():
            _bloom_model = joblib.load(BLOOM_MODEL_PATH)
        else:
            raise RuntimeError(f"Bloom model not found at {BLOOM_MODEL_PATH}")
    
    if _questions_db is None:
        if QUESTIONS_DB_PATH.exists():
            with open(QUESTIONS_DB_PATH, 'r', encoding='utf-8') as f:
                _questions_db = json.load(f)
        else:
            raise RuntimeError(f"Questions database not found at {QUESTIONS_DB_PATH}")
    
    return _difficulty_model, _bloom_model, _questions_db


def classify_difficulty(question: str) -> str:
    """Classify question difficulty: Easy, Medium, or Hard."""
    difficulty_model, _, _ = load_models()
    prediction = difficulty_model.predict([question])[0]
    return prediction.capitalize()


def classify_bloom(question: str) -> str:
    """Classify question by Bloom's taxonomy level."""
    _, bloom_model, _ = load_models()
    prediction = bloom_model.predict([question])[0]
    return prediction.capitalize()


def estimate_time(question: str, difficulty: str) -> int:
    """Estimate time to answer question in minutes."""
    word_count = len(question.split())
    
    base_time = max(1, word_count // 8)  # ~8 words per minute reading speed
    
    difficulty_multiplier = {
        'easy': 1.0,
        'medium': 1.5,
        'hard': 2.5
    }
    
    return int(base_time * difficulty_multiplier.get(difficulty.lower(), 1.5))


def classify_length(question: str) -> str:
    """Classify question by expected answer length."""
    word_count = len(question.split())
    
    if word_count < 15:
        return "Short"
    elif word_count < 30:
        return "Medium"
    else:
        return "Long"


def get_difficulty_score(difficulty: str) -> int:
    """Convert difficulty to numeric score (1-3)."""
    score_map = {'easy': 1, 'medium': 2, 'hard': 3}
    return score_map.get(difficulty.lower(), 2)


def get_sample_questions(
    subject: str,
    topics: List[str],
    num_questions: int,
    difficulty_ratio: Dict[str, float]
) -> List[Dict]:
    """Sample questions from database based on criteria."""
    _, _, questions_db = load_models()
    
    # Sample questions from the database
    # Since we don't have metadata for topics, we'll use all available questions
    sampled = random.sample(
        questions_db,
        min(num_questions, len(questions_db))
    )
    
    # Classify sampled questions
    classified_questions = []
    for q in sampled:
        question_text = q.get('question', '')
        
        difficulty = classify_difficulty(question_text)
        bloom = classify_bloom(question_text)
        
        classified_questions.append({
            'question_text': question_text,
            'difficulty': {
                'conceptual': difficulty,
                'bloom_level': bloom,
                'length_category': classify_length(question_text),
                'estimated_time_minutes': estimate_time(question_text, difficulty)
            }
        })
    
    return classified_questions


def generate_paper_from_model(
    subject: str,
    grade_level: str,
    topics: List[str],
    total_marks: int,
    exam_duration_minutes: int,
    num_questions: int,
    question_types: List[str],
    difficulty_ratio: Dict[str, float]
) -> Dict:
    """Generate a question paper using trained models and question database."""
    
    # Get sample questions
    questions = get_sample_questions(subject, topics, num_questions, difficulty_ratio)
    
    # Allocate marks proportionally
    marks_per_question = total_marks // num_questions
    
    # Format questions according to requested structure
    formatted_questions = []
    for i, q in enumerate(questions, 1):
        # Randomly select a question type
        question_type = random.choice(question_types)
        
        # Create a reasonable model answer based on question type
        model_answer = generate_model_answer(q['question_text'], question_type)
        
        # Extract key concepts from question
        key_concepts = extract_key_concepts(q['question_text'])
        
        formatted_questions.append({
            'question_number': i,
            'question_text': q['question_text'],
            'question_type': question_type,
            'marks': marks_per_question,
            'difficulty': q['difficulty'],
            'model_answer': model_answer,
            'key_concepts': key_concepts
        })
    
    # Calculate analytics
    bloom_dist = {'Remember': 0, 'Understand': 0, 'Apply': 0, 'Analyze': 0, 'Evaluate': 0, 'Create': 0}
    diff_dist = {'Easy': 0, 'Medium': 0, 'Hard': 0}
    len_dist = {'Short': 0, 'Medium': 0, 'Long': 0}
    total_time = 0
    
    for q in formatted_questions:
        bloom_dist[q['difficulty']['bloom_level']] += 1
        diff_dist[q['difficulty']['conceptual']] += 1
        len_dist[q['difficulty']['length_category']] += 1
        total_time += q['difficulty']['estimated_time_minutes']
    
    # Calculate average difficulty score
    diff_score = (
        diff_dist['Easy'] * 1 + 
        diff_dist['Medium'] * 2 + 
        diff_dist['Hard'] * 3
    ) / len(formatted_questions)
    
    return {
        'paper_title': f'{subject} - {grade_level} Assessment',
        'subject': subject,
        'total_marks': total_marks,
        'duration_minutes': exam_duration_minutes,
        'questions': formatted_questions,
        'analytics': {
            'bloom_distribution': bloom_dist,
            'difficulty_distribution': diff_dist,
            'length_distribution': len_dist,
            'total_estimated_time': total_time,
            'avg_difficulty_score': round(diff_score, 2)
        }
    }


def extract_key_concepts(question: str) -> List[str]:
    """Extract key concepts/keywords from a question."""
    # Simple extraction based on word importance
    stop_words = {'the', 'a', 'an', 'and', 'or', 'is', 'are', 'be', 'what', 'how', 'why', 'when', 'where', 'which', 'that', 'this', 'in', 'on', 'at', 'to', 'for'}
    
    words = question.lower().split()
    concepts = [w.strip('.,!?;:') for w in words if w not in stop_words and len(w) > 3]
    
    # Remove duplicates while preserving order
    seen = set()
    unique_concepts = []
    for c in concepts:
        if c not in seen:
            unique_concepts.append(c)
            seen.add(c)
    
    return unique_concepts[:5]  # Return top 5 concepts


def generate_model_answer(question: str, question_type: str) -> str:
    """Generate a template model answer based on question and type."""
    if question_type == 'mcq':
        return 'Option A is the correct answer.'
    elif question_type == 'short':
        concepts = extract_key_concepts(question)
        return f'The answer should include: {", ".join(concepts)}.'
    elif question_type == 'long':
        # Extract a longer-form answer structure
        concepts = extract_key_concepts(question)
        answer_parts = [
            f'Introduction: {concepts[0] if concepts else "key concept"} is important because...',
            f'Main points: Discuss {", ".join(concepts[1:3] if len(concepts) > 1 else concepts)}',
            'Conclusion: Summarize the key takeaways.'
        ]
        return ' '.join(answer_parts)
    else:  # descriptive
        concepts = extract_key_concepts(question)
        return f'Provide a detailed explanation covering: {", ".join(concepts)}. Include examples and diagrams where applicable.'


def search_questions_by_topic(topic: str, limit: int = 10) -> List[Dict]:
    """Search questions by topic from the database."""
    _, _, questions_db = load_models()
    
    # Simple search - look for topic keywords in questions
    topic_lower = topic.lower()
    matching = [q for q in questions_db if topic_lower in q.get('question', '').lower()]
    
    return matching[:limit]


def get_database_stats() -> Dict:
    """Get statistics about the questions database."""
    _, _, questions_db = load_models()
    
    if not questions_db:
        return {}
    
    df = pd.DataFrame(questions_db)
    
    return {
        'total_questions': len(questions_db),
        'difficulty_distribution': df['difficulty'].value_counts().to_dict() if 'difficulty' in df else {},
        'bloom_distribution': df['bloom'].value_counts().to_dict() if 'bloom' in df else {},
        'average_question_length': int(df['question'].apply(lambda x: len(x.split())).mean()) if 'question' in df else 0,
    }
