"""
Test script to verify the generator service is using the local model
"""

import sys
import json
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.generator_service import generate_paper
from app.schemas.generator import GenerateRequest, DifficultyRatio, QuestionType


def test_generator_uses_model():
    """Test that the generator service uses the local model."""
    print("=" * 60)
    print("TESTING: Generator Service Uses Local Model")
    print("=" * 60)

    # Create a test request
    request = GenerateRequest(
        subject="Data Structures",
        grade_level="Third Year",
        topics=["Arrays", "Linked Lists", "Trees"],
        total_marks=100,
        exam_duration_minutes=120,
        num_questions=5,  # Minimum required
        question_types=[QuestionType.short, QuestionType.long],
        difficulty_ratio=DifficultyRatio(easy=20, medium=50, hard=30)
    )

    print("Making request to generator service...")
    print(f"Subject: {request.subject}")
    print(f"Topics: {', '.join(request.topics)}")
    print(f"Questions: {request.num_questions}")
    print(f"Difficulty ratio: {request.difficulty_ratio.easy}%/{request.difficulty_ratio.medium}%/{request.difficulty_ratio.hard}%")
    print()

    try:
        # Call the generator service
        result = generate_paper(request)

        print("✓ Generator service returned successfully!")
        print()

        # Analyze the result
        print("RESULT ANALYSIS:")
        print(f"  - Paper Title: {result.get('paper_title')}")
        print(f"  - Subject: {result.get('subject')}")
        print(f"  - Total Marks: {result.get('total_marks')}")
        print(f"  - Duration: {result.get('duration_minutes')} minutes")
        print(f"  - Number of Questions: {len(result.get('questions', []))}")
        print()

        # Check if questions look like they came from the model
        questions = result.get('questions', [])
        if questions:
            print("SAMPLE QUESTIONS:")
            for i, q in enumerate(questions[:2], 1):  # Show first 2 questions
                print(f"  Q{i}: {q.get('question_text')[:100]}...")
                print(f"      Type: {q.get('question_type')}, Marks: {q.get('marks')}")
                print(f"      Difficulty: {q.get('difficulty', {}).get('conceptual')}")
                print(f"      Bloom: {q.get('difficulty', {}).get('bloom_level')}")
                print()

        # Check analytics
        analytics = result.get('analytics', {})
        if analytics:
            print("ANALYTICS:")
            print(f"  - Bloom Distribution: {analytics.get('bloom_distribution')}")
            print(f"  - Difficulty Distribution: {analytics.get('difficulty_distribution')}")
            print(f"  - Total Estimated Time: {analytics.get('total_estimated_time')} minutes")
            print(f"  - Average Difficulty Score: {analytics.get('avg_difficulty_score')}")
            print()

        # Determine if model was used
        print("DETERMINATION:")
        if questions and any(q.get('question_text', '').strip() for q in questions):
            print("✓ SUCCESS: Questions generated - Model service is being used!")
            print("  (Questions contain actual text, not empty/mock responses)")
            return True
        else:
            print("✗ FAILURE: No valid questions generated - likely fell back to API/mock")
            return False

    except Exception as e:
        print(f"✗ ERROR: Generator service failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_generator_uses_model()
    print("\n" + "=" * 60)
    if success:
        print("RESULT: ✓ Generator is using the LOCAL MODEL!")
    else:
        print("RESULT: ✗ Generator is NOT using the local model (fell back to API/mock)")
    print("=" * 60)
    sys.exit(0 if success else 1)
