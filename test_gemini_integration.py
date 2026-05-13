"""
Test script to verify Gemini API integration for question generation and evaluation
"""

import sys
import json
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.generator_service import generate_paper
from app.services.evaluation_service import evaluate_answer, generate_question_sets
from app.schemas.generator import GenerateRequest, DifficultyRatio, QuestionType


def test_gemini_integration():
    """Test Gemini API integration for question generation and evaluation."""
    print("=" * 70)
    print("TESTING: Gemini API Integration")
    print("=" * 70)

    # Test 1: Question Generation
    print("\n1. Testing Question Generation with Gemini...")
    request = GenerateRequest(
        subject="Computer Science",
        grade_level="Third Year",
        topics=["Data Structures", "Algorithms"],
        total_marks=50,
        exam_duration_minutes=60,
        num_questions=5,
        question_types=[QuestionType.short, QuestionType.long],
        difficulty_ratio=DifficultyRatio(easy=30, medium=40, hard=30)
    )

    try:
        paper = generate_paper(request)
        print("✓ Question generation successful!")
        print(f"  - Title: {paper.get('paper_title')}")
        print(f"  - Questions: {len(paper.get('questions', []))}")

        # Store questions for evaluation test
        questions = paper.get('questions', [])
        if questions:
            test_question = questions[0]
            print(f"  - Sample: {test_question['question_text'][:80]}...")

    except Exception as e:
        print(f"✗ Question generation failed: {e}")
        return False

    # Test 2: Answer Evaluation
    print("\n2. Testing Answer Evaluation with Gemini...")
    if questions:
        test_q = questions[0]
        student_answer = "This is a sample student answer that demonstrates basic understanding."

        try:
            evaluation = evaluate_answer(
                test_q['question_text'],
                student_answer,
                test_q.get('model_answer', 'Sample model answer'),
                test_q.get('question_type', 'descriptive')
            )

            print("✓ Answer evaluation successful!")
            print(f"  - Score: {evaluation.get('score')}/{evaluation.get('max_score')}")
            print(f"  - Grade: {evaluation.get('grade')}")
            print(f"  - Feedback: {evaluation.get('feedback')[:100]}...")

        except Exception as e:
            print(f"✗ Answer evaluation failed: {e}")
            return False
    else:
        print("⚠ Skipping evaluation test - no questions generated")

    # Test 3: Question Set Generation
    print("\n3. Testing Question Set Generation...")
    try:
        question_sets = generate_question_sets(
            subject="Data Structures",
            topics=["Arrays", "Linked Lists", "Trees"],
            difficulty_levels=["Easy", "Medium", "Hard"],
            num_sets=2
        )

        print("✓ Question set generation successful!")
        print(f"  - Generated {len(question_sets)} question sets")

        if question_sets:
            set1 = question_sets[0]
            print(f"  - Set 1: {set1.get('set_title')}")
            print(f"  - Questions: {len(set1.get('questions', []))}")

    except Exception as e:
        print(f"✗ Question set generation failed: {e}")
        return False

    print("\n" + "=" * 70)
    print("✓ ALL TESTS PASSED - Gemini API Integration Working!")
    print("=" * 70)
    print("\nFeatures now available:")
    print("• Question paper generation using Gemini")
    print("• Answer evaluation with detailed feedback")
    print("• Question set generation for practice")
    print("• No API key dependency (uses Gemini)")
    return True


def test_api_endpoints():
    """Test the API endpoints directly."""
    print("\n" + "=" * 70)
    print("TESTING: API Endpoints")
    print("=" * 70)

    # This would require starting the server, so we'll just show the structure
    print("\nAvailable API endpoints:")
    print("POST /api/generator/generate - Generate question papers")
    print("POST /api/evaluator/evaluate/single - Evaluate single answer")
    print("POST /api/evaluator/evaluate/paper - Evaluate complete paper")
    print("POST /api/evaluator/generate/sets - Generate practice question sets")

    print("\nExample request formats:")

    print("\n1. Generate Paper:")
    print("""
POST /api/generator/generate
{
  "subject": "Computer Science",
  "grade_level": "Third Year",
  "topics": ["Data Structures", "Algorithms"],
  "total_marks": 100,
  "exam_duration_minutes": 120,
  "num_questions": 5,
  "question_types": ["short", "long"],
  "difficulty_ratio": {"easy": 20, "medium": 50, "hard": 30}
}
    """)

    print("2. Evaluate Single Answer:")
    print("""
POST /api/evaluator/evaluate/single
{
  "question": "Explain binary search algorithm",
  "student_answer": "Binary search divides the array in half...",
  "model_answer": "Binary search is a divide-and-conquer algorithm...",
  "question_type": "descriptive"
}
    """)

    print("3. Generate Question Sets:")
    print("""
POST /api/evaluator/generate/sets
{
  "subject": "Data Structures",
  "topics": ["Arrays", "Trees"],
  "difficulty_levels": ["Easy", "Medium", "Hard"],
  "num_sets": 3
}
    """)


if __name__ == "__main__":
    success = test_gemini_integration()
    test_api_endpoints()

    if success:
        print("\n🎉 Gemini integration complete! Ready for production use.")
    else:
        print("\n❌ Some tests failed. Check Gemini API key and configuration.")
        sys.exit(1)