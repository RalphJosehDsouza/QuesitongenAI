"""
Test script to verify model service integration
"""

import sys
import json
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.model_service import (
    load_models,
    classify_difficulty,
    classify_bloom,
    get_database_stats,
    generate_paper_from_model
)


def test_model_loading():
    """Test that models can be loaded successfully."""
    print("Testing model loading...")
    try:
        diff_model, bloom_model, questions_db = load_models()
        print(f"✓ Models loaded successfully")
        print(f"  - Difficulty model: {type(diff_model)}")
        print(f"  - Bloom model: {type(bloom_model)}")
        print(f"  - Questions in database: {len(questions_db)}")
        return True
    except Exception as e:
        print(f"✗ Failed to load models: {e}")
        return False


def test_classification():
    """Test question classification."""
    print("\nTesting question classification...")
    
    test_questions = [
        "Define the concept of inheritance in object-oriented programming.",
        "Analyze the time complexity of the quicksort algorithm and compare it with merge sort.",
        "Create a new data structure that efficiently handles both insertion and deletion."
    ]
    
    for q in test_questions:
        try:
            difficulty = classify_difficulty(q)
            bloom = classify_bloom(q)
            print(f"✓ Question classified")
            print(f"  Q: {q[:60]}...")
            print(f"  Difficulty: {difficulty}, Bloom: {bloom}")
        except Exception as e:
            print(f"✗ Classification failed: {e}")
            return False
    
    return True


def test_database_stats():
    """Test database statistics."""
    print("\nTesting database statistics...")
    try:
        stats = get_database_stats()
        print(f"✓ Database statistics retrieved:")
        for key, value in stats.items():
            print(f"  - {key}: {value}")
        return True
    except Exception as e:
        print(f"✗ Failed to get statistics: {e}")
        return False


def test_paper_generation():
    """Test question paper generation."""
    print("\nTesting question paper generation...")
    try:
        paper = generate_paper_from_model(
            subject="Data Structures",
            grade_level="Third Year",
            topics=["Arrays", "Linked Lists", "Trees"],
            total_marks=100,
            exam_duration_minutes=120,
            num_questions=5,
            question_types=["short", "long"],
            difficulty_ratio={'easy': 20, 'medium': 50, 'hard': 30}
        )
        
        print(f"✓ Paper generated successfully")
        print(f"  - Title: {paper.get('paper_title')}")
        print(f"  - Subject: {paper.get('subject')}")
        print(f"  - Total marks: {paper.get('total_marks')}")
        print(f"  - Number of questions: {len(paper.get('questions', []))}")
        print(f"  - Bloom distribution: {paper.get('analytics', {}).get('bloom_distribution')}")
        print(f"  - Difficulty distribution: {paper.get('analytics', {}).get('difficulty_distribution')}")
        
        # Display first question
        if paper.get('questions'):
            q = paper['questions'][0]
            print(f"\n  Sample question:")
            print(f"    Q{q.get('question_number')}: {q.get('question_text')[:80]}...")
            print(f"    Type: {q.get('question_type')}, Marks: {q.get('marks')}")
            print(f"    Difficulty: {q.get('difficulty', {}).get('conceptual')}")
            print(f"    Bloom: {q.get('difficulty', {}).get('bloom_level')}")
        
        return True
    except Exception as e:
        print(f"✗ Failed to generate paper: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 70)
    print("MODEL SERVICE INTEGRATION TEST")
    print("=" * 70)
    
    tests_passed = 0
    tests_total = 4
    
    if test_model_loading():
        tests_passed += 1
    if test_classification():
        tests_passed += 1
    if test_database_stats():
        tests_passed += 1
    if test_paper_generation():
        tests_passed += 1
    
    print("\n" + "=" * 70)
    print(f"RESULTS: {tests_passed}/{tests_total} tests passed")
    print("=" * 70)
    
    if tests_passed == tests_total:
        print("✓ All tests passed! Model service is ready to use.")
        return 0
    else:
        print("✗ Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
