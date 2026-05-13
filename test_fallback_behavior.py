"""
Test to demonstrate fallback behavior when model is unavailable
"""

import sys
import os
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.generator_service import generate_paper
from app.schemas.generator import GenerateRequest, DifficultyRatio, QuestionType


def test_fallback_behavior():
    """Test what happens when model service fails."""
    print("=" * 60)
    print("TESTING: Fallback Behavior When Model Fails")
    print("=" * 60)

    # Temporarily rename model files to simulate failure
    model_dir = Path(__file__).parent / "model" / "models"
    backup_names = {}

    try:
        # Rename model files to make them unavailable
        for file in model_dir.glob("*.pkl"):
            backup_name = file.with_suffix('.pkl.backup')
            file.rename(backup_name)
            backup_names[file] = backup_name
            print(f"Temporarily disabled: {file.name}")

        print("\nTesting generator with models disabled...")

        # Create a test request
        request = GenerateRequest(
            subject="Data Structures",
            grade_level="Third Year",
            topics=["Arrays", "Linked Lists"],
            total_marks=50,
            exam_duration_minutes=60,
            num_questions=5,
            question_types=[QuestionType.short],
            difficulty_ratio=DifficultyRatio(easy=30, medium=40, hard=30)
        )

        # Call the generator service
        result = generate_paper(request)

        print("✓ Generator service returned successfully (using fallback)!")
        print(f"  - Paper Title: {result.get('paper_title')}")
        print(f"  - Number of Questions: {len(result.get('questions', []))}")

        # Check if it looks like mock data
        questions = result.get('questions', [])
        if questions:
            q1_text = questions[0].get('question_text', '')
            print(f"  - Sample Question: {q1_text[:80]}...")

            # Mock questions typically have physics/calculations patterns
            mock_patterns = ['calculate', 'newton', 'force', 'energy', 'derive', 'analyze']
            if any(phrase in q1_text.lower() for phrase in mock_patterns):
                print("  - ✓ Using MOCK data (as expected)")
                return "mock"
            else:
                print("  - ? Using API data (unexpected)")
                return "api"

    except Exception as e:
        print(f"✗ Generator failed completely: {e}")
        return "failed"

    finally:
        # Restore model files
        print("\nRestoring model files...")
        for original, backup in backup_names.items():
            backup.rename(original)
            print(f"Restored: {original.name}")


if __name__ == "__main__":
    result = test_fallback_behavior()
    print("\n" + "=" * 60)
    if result == "mock":
        print("RESULT: ✓ Fallback to mock data works correctly!")
    elif result == "api":
        print("RESULT: ? Fell back to API (check if API keys are configured)")
    else:
        print("RESULT: ✗ Fallback failed completely")
    print("=" * 60)
