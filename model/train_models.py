"""
Model Training Script
Extracts questions from PDF exam papers and trains ML models for difficulty and Bloom's classification.
"""

import os
import re
import json
import random
from pathlib import Path
from typing import List, Tuple, Dict
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
import joblib

try:
    import pdfplumber
except ImportError:
    pdfplumber = None


BLOOM_KEYWORDS = {
    'remember': ['define', 'list', 'state', 'recall', 'identify', 'name', 'describe', 'memorize', 'label'],
    'understand': ['explain', 'describe', 'discuss', 'summarize', 'paraphrase', 'clarify', 'interpret'],
    'apply': ['apply', 'solve', 'calculate', 'use', 'demonstrate', 'compute', 'execute', 'implement'],
    'analyze': ['analyze', 'compare', 'contrast', 'distinguish', 'break', 'examine', 'distinguish', 'differentiate'],
    'evaluate': ['evaluate', 'justify', 'critique', 'assess', 'defend', 'support', 'judge', 'argue'],
    'create': ['design', 'create', 'generate', 'produce', 'construct', 'develop', 'synthesize', 'compose']
}

DIFFICULTY_KEYWORDS = {
    'easy': ['state', 'list', 'define', 'write', 'name', 'recall'],
    'hard': ['design', 'analyze', 'synthesize', 'optimize', 'prove', 'derive', 'complex', 'algorithm']
}


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text content from a PDF file."""
    if not pdfplumber:
        return ""
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error extracting from {pdf_path}: {e}")
        return ""


def extract_questions_from_text(text: str) -> List[str]:
    """Extract individual questions from exam paper text."""
    questions = []
    
    # Common question patterns in exam papers
    patterns = [
        r'(?:^|\n)\s*(?:Q\d+\.?|q\d+\.?|\d{1,2}\.)\s+(.+?)(?=\n\s*(?:Q\d+\.?|q\d+\.?|\d{1,2}\.|$))',
        r'(?:^|\n)\s*([A-Z][^.!?]*[.!?])(?=\n)',
    ]
    
    # Split by question-like patterns
    lines = text.split('\n')
    current_q = ""
    
    for line in lines:
        line = line.strip()
        if not line:
            if current_q and len(current_q.split()) > 3:
                questions.append(current_q.strip())
            current_q = ""
            continue
        
        # Check if line starts with question marker
        if re.match(r'^(Q\d+|q\d+|\d{1,2})\W', line) or (current_q == "" and len(line) > 10):
            if current_q and len(current_q.split()) > 3:
                questions.append(current_q.strip())
            current_q = line
        else:
            if current_q:
                current_q += " " + line
    
    if current_q and len(current_q.split()) > 3:
        questions.append(current_q.strip())
    
    # Clean up questions
    clean_questions = []
    for q in questions:
        # Remove question markers
        q = re.sub(r'^(Q\d+|q\d+|\d{1,2})[.)\s]+', '', q).strip()
        # Remove page numbers and artifact
        q = re.sub(r'\(\s*\d+\s*\)', '', q)
        q = re.sub(r'(^|[^a-z])(a|b|c|d|i|ii|iii)\)', '', q, flags=re.IGNORECASE)
        
        if len(q) > 10 and len(q.split()) > 2 and not q.startswith('Page'):
            clean_questions.append(q)
    
    return clean_questions


def load_questions_from_pdfs(folder: str) -> List[str]:
    """Load and extract questions from all PDFs in a folder."""
    all_questions = []
    pdf_files = list(Path(folder).glob('*.pdf'))
    
    print(f"Found {len(pdf_files)} PDF files")
    
    for i, pdf_path in enumerate(pdf_files, 1):
        print(f"  Processing {i}/{len(pdf_files)}: {pdf_path.name}...")
        text = extract_text_from_pdf(str(pdf_path))
        
        if text:
            questions = extract_questions_from_text(text)
            all_questions.extend(questions)
            print(f"    Extracted {len(questions)} questions")
    
    print(f"\nTotal questions extracted: {len(all_questions)}")
    return all_questions


def label_difficulty(q: str) -> str:
    """Label question difficulty based on features."""
    q_lower = q.lower()
    word_count = len(q.split())
    
    # Check for hard keywords
    if any(k in q_lower for k in DIFFICULTY_KEYWORDS['hard']):
        return 'hard'
    
    # Check for easy keywords
    if any(k in q_lower for k in DIFFICULTY_KEYWORDS['easy']):
        return 'easy'
    
    # Default based on length
    if word_count < 10:
        return 'easy'
    elif word_count < 25:
        return 'medium'
    else:
        return 'hard'


def label_bloom(q: str) -> str:
    """Label question by Bloom's taxonomy level."""
    q_lower = q.lower()
    
    # Check each level in order of cognitive complexity
    for level in ['create', 'evaluate', 'analyze', 'apply', 'understand', 'remember']:
        if any(k in q_lower for k in BLOOM_KEYWORDS[level]):
            return level
    
    # Default based on question length (longer = more complex)
    word_count = len(q.split())
    if word_count < 10:
        return 'remember'
    elif word_count < 20:
        return 'understand'
    elif word_count < 35:
        return 'apply'
    else:
        return 'analyze'


def label_length_category(q: str) -> str:
    """Label question by expected answer length."""
    word_count = len(q.split())
    
    if word_count < 15:
        return 'short'
    elif word_count < 30:
        return 'medium'
    else:
        return 'long'


def estimate_time(q: str, difficulty: str) -> int:
    """Estimate time needed to answer question in minutes."""
    word_count = len(q.split())
    
    base_time = max(1, word_count // 8)  # ~8 words per minute reading speed
    
    difficulty_multiplier = {
        'easy': 1.0,
        'medium': 1.5,
        'hard': 2.5
    }
    
    return int(base_time * difficulty_multiplier.get(difficulty, 1.5))


def prepare_dataset(questions: List[str]) -> pd.DataFrame:
    """Prepare dataset with labels."""
    print("Preparing dataset...")
    
    data = {
        'question': questions,
        'difficulty': [label_difficulty(q) for q in questions],
        'bloom': [label_bloom(q) for q in questions],
        'length_category': [label_length_category(q) for q in questions],
        'estimated_time': [estimate_time(q, label_difficulty(q)) for q in questions]
    }
    
    df = pd.DataFrame(data)
    
    # Add synthetic variations to balance dataset
    if len(df) < 100:
        print(f"  Dataset has {len(df)} questions. Adding variations...")
        additional_rows = []
        for _ in range(max(0, 100 - len(df))):
            row = df.sample(1).iloc[0].copy()
            additional_rows.append(row)
        df = pd.concat([df, pd.DataFrame(additional_rows)], ignore_index=True)
    
    print(f"  Final dataset size: {len(df)} samples")
    print(f"  Difficulty distribution:\n{df['difficulty'].value_counts()}")
    print(f"  Bloom distribution:\n{df['bloom'].value_counts()}")
    
    return df


def train_models(df: pd.DataFrame, model_dir: str) -> Tuple[object, object]:
    """Train difficulty and Bloom's classifier models."""
    print("\nTraining models...")
    
    Path(model_dir).mkdir(parents=True, exist_ok=True)
    
    # Train difficulty classifier
    print("  Training difficulty classifier...")
    X_diff_train, X_diff_test, y_diff_train, y_diff_test = train_test_split(
        df['question'], df['difficulty'], test_size=0.2, random_state=42, stratify=df['difficulty']
    )
    
    difficulty_model = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=500, ngram_range=(1, 2))),
        ('clf', LogisticRegression(max_iter=1000, random_state=42))
    ])
    
    difficulty_model.fit(X_diff_train, y_diff_train)
    diff_score = difficulty_model.score(X_diff_test, y_diff_test)
    print(f"    Difficulty model accuracy: {diff_score:.3f}")
    
    # Save difficulty model
    joblib.dump(difficulty_model, os.path.join(model_dir, 'difficulty_model.pkl'))
    
    # Train Bloom's classifier
    print("  Training Bloom's taxonomy classifier...")
    X_bloom_train, X_bloom_test, y_bloom_train, y_bloom_test = train_test_split(
        df['question'], df['bloom'], test_size=0.2, random_state=42, stratify=df['bloom']
    )
    
    bloom_model = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=500, ngram_range=(1, 2))),
        ('clf', LogisticRegression(max_iter=1000, random_state=42))
    ])
    
    bloom_model.fit(X_bloom_train, y_bloom_train)
    bloom_score = bloom_model.score(X_bloom_test, y_bloom_test)
    print(f"    Bloom's model accuracy: {bloom_score:.3f}")
    
    # Save Bloom's model
    joblib.dump(bloom_model, os.path.join(model_dir, 'bloom_model.pkl'))
    
    # Save question database
    df.to_json(os.path.join(model_dir, 'questions_database.json'), orient='records')
    print(f"    Saved {len(df)} questions to database")
    
    print("\nModels trained and saved successfully!")
    return difficulty_model, bloom_model


def main():
    """Main training pipeline."""
    print("=" * 60)
    print("Question Paper Generator - Model Training")
    print("=" * 60)
    
    # Paths
    script_dir = Path(__file__).parent
    data_folder = script_dir / 'data'
    model_dir = script_dir / 'models'
    
    # Check if data folder exists
    if not data_folder.exists():
        print(f"Error: Data folder not found at {data_folder}")
        return
    
    # Extract questions from PDFs
    print("\n1. Extracting questions from PDFs...")
    questions = load_questions_from_pdfs(str(data_folder))
    
    if not questions:
        print("No questions extracted. Check PDF files and data folder.")
        return
    
    # Remove duplicates and clean
    questions = list(set(questions))
    random.shuffle(questions)
    
    print(f"  Cleaned dataset: {len(questions)} unique questions")
    
    # Prepare dataset
    df = prepare_dataset(questions)
    
    # Train models
    train_models(df, str(model_dir))
    
    print("\n" + "=" * 60)
    print("Training complete!")
    print(f"Models saved to: {model_dir}")
    print("=" * 60)


if __name__ == "__main__":
    main()
