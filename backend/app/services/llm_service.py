"""
LLM Service - Multi-Provider API Integration

Note: This service supports multiple LLM providers including Gemini, Claude, and OpenAI.
For demo purposes, a mock implementation is provided that generates realistic sample data.
"""

import os
import random
from app.config import settings

# Try to import optional providers
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import google.genai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

MODEL = "claude-sonnet-4-20250514"
OPENAI_MODEL = "gpt-4.1-mini"
GEMINI_MODEL = "gemini-1.5-flash"


def _try_provider(provider: str, system_prompt: str, user_prompt: str, max_tokens: int) -> str:
    """Try a single LLM provider. Returns text on success, empty string on failure."""
    if provider == "anthropic" and ANTHROPIC_AVAILABLE and settings.ANTHROPIC_API_KEY:
        try:
            client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
            message = client.messages.create(
                model=MODEL,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            return message.content[0].text
        except Exception as e:
            print(f"[WARN] Anthropic API failed: {e}")

    if provider == "openai" and OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
        try:
            openai.api_key = settings.OPENAI_API_KEY
            response = openai.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=max_tokens,
                temperature=0.2,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"[WARN] OpenAI API failed: {e}")

    if provider == "gemini" and GEMINI_AVAILABLE and settings.GEMINI_API_KEY:
        try:
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            combined_prompt = f"{system_prompt}\n\n{user_prompt}"
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=combined_prompt,
                config={
                    "max_output_tokens": max_tokens,
                    "temperature": 0.2,
                }
            )
            return response.text
        except Exception as e:
            print(f"[WARN] Gemini API failed: {e}")

    return ""


def call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 4096) -> str:
    """Call LLM providers in priority order: configured → alternates → empty (mock).
    
    Never raises on API failure when MOCK_FALLBACK is True.
    """
    provider = settings.LLM_PROVIDER.lower()

    # 1. Try primary provider
    result = _try_provider(provider, system_prompt, user_prompt, max_tokens)
    if result:
        return result

    # 2. Try alternate providers (non-recursively)
    alternates = [p for p in ["gemini", "openai", "anthropic"] if p != provider]
    for alt in alternates:
        result = _try_provider(alt, system_prompt, user_prompt, max_tokens)
        if result:
            print(f"[INFO] Primary ({provider}) failed, used {alt} instead")
            return result

    # 3. All providers failed
    if not settings.MOCK_FALLBACK:
        raise RuntimeError(f"All LLM providers failed (primary: {provider})")
    
    print("[WARN] All LLM providers failed — using mock fallback")
    return ""


# Sample data for mock generation
SAMPLE_QUESTIONS = {
    "Physics": [
        {
            "text": "State Newton's First Law of Motion and give two examples from daily life.",
            "type": "short",
            "marks": 3,
            "conceptual": "Easy",
            "bloom": "Remember",
            "length": "Short",
            "time": 5,
            "answer": "Newton's First Law states that an object remains at rest or in uniform motion unless acted upon by an external force. Examples: (1) A book stays on a table until pushed. (2) Passengers in a moving car lean backward when the car suddenly accelerates.",
            "concepts": ["inertia", "rest", "motion", "external force"]
        },
        {
            "text": "Derive the equation of motion v = u + at using graphical method.",
            "type": "long",
            "marks": 5,
            "conceptual": "Medium",
            "bloom": "Apply",
            "length": "Long",
            "time": 12,
            "answer": "Consider a velocity-time graph with initial velocity u and final velocity v over time t. The slope of the line gives acceleration: a = (v-u)/t. Rearranging: v = u + at. The area under the graph gives displacement.",
            "concepts": ["velocity-time graph", "acceleration", "slope", "equations of motion"]
        },
        {
            "text": "Analyze the energy transformations in a pendulum swing. Why does the pendulum eventually stop?",
            "type": "descriptive",
            "marks": 8,
            "conceptual": "Hard",
            "bloom": "Analyze",
            "length": "Long",
            "time": 18,
            "answer": "In a pendulum: At highest point - maximum potential energy, zero kinetic energy. At lowest point - maximum kinetic energy, minimum potential energy. Energy transforms between PE and KE. The pendulum stops due to air resistance and friction at the pivot, converting mechanical energy to heat.",
            "concepts": ["potential energy", "kinetic energy", "energy conservation", "friction", "air resistance"]
        },
        {
            "text": "Calculate the work done when a force of 20N displaces an object by 5m at an angle of 30°.",
            "type": "short",
            "marks": 4,
            "conceptual": "Medium",
            "bloom": "Apply",
            "length": "Short",
            "time": 7,
            "answer": "Work = F × d × cos(θ) = 20 × 5 × cos(30°) = 100 × 0.866 = 86.6 Joules",
            "concepts": ["work", "force", "displacement", "angle", "cosine"]
        },
        {
            "text": "Evaluate the statement: 'Energy can be created but cannot be destroyed.' Is this correct? Justify.",
            "type": "descriptive",
            "marks": 6,
            "conceptual": "Hard",
            "bloom": "Evaluate",
            "length": "Medium",
            "time": 15,
            "answer": "The statement is INCORRECT. According to the Law of Conservation of Energy, energy cannot be created OR destroyed, only transformed from one form to another. The statement incorrectly suggests energy can be created, which violates this fundamental law.",
            "concepts": ["conservation of energy", "energy transformation", "first law of thermodynamics"]
        }
    ],
    "Chemistry": [
        {
            "text": "Define ionic bond and give two examples.",
            "type": "short",
            "marks": 3,
            "conceptual": "Easy",
            "bloom": "Remember",
            "length": "Short",
            "time": 5,
            "answer": "Ionic bond is the electrostatic attraction between oppositely charged ions formed by transfer of electrons. Examples: NaCl (Sodium chloride), MgO (Magnesium oxide).",
            "concepts": ["ionic bond", "ions", "electron transfer", "electrostatic attraction"]
        },
        {
            "text": "Balance the chemical equation: Fe + H₂O → Fe₃O₄ + H₂",
            "type": "short",
            "marks": 3,
            "conceptual": "Medium",
            "bloom": "Apply",
            "length": "Short",
            "time": 6,
            "answer": "3Fe + 4H₂O → Fe₃O₄ + 4H₂",
            "concepts": ["balancing equations", "stoichiometry", "conservation of mass"]
        },
        {
            "text": "Explain the periodic trends in atomic radius across a period and down a group with reasons.",
            "type": "long",
            "marks": 6,
            "conceptual": "Hard",
            "bloom": "Understand",
            "length": "Long",
            "time": 14,
            "answer": "Across a period (left to right): Atomic radius decreases due to increasing nuclear charge pulling electrons closer. Down a group: Atomic radius increases due to addition of new electron shells. Effective nuclear charge and shielding effect determine these trends.",
            "concepts": ["atomic radius", "periodic trends", "nuclear charge", "electron shells", "shielding effect"]
        }
    ],
    "Mathematics": [
        {
            "text": "Solve for x: 2x + 5 = 15",
            "type": "short",
            "marks": 2,
            "conceptual": "Easy",
            "bloom": "Apply",
            "length": "Short",
            "time": 3,
            "answer": "2x = 15 - 5 = 10, therefore x = 5",
            "concepts": ["linear equations", "algebraic manipulation"]
        },
        {
            "text": "Find the derivative of f(x) = 3x³ - 2x² + 5x - 7",
            "type": "short",
            "marks": 3,
            "conceptual": "Medium",
            "bloom": "Apply",
            "length": "Short",
            "time": 5,
            "answer": "f'(x) = 9x² - 4x + 5",
            "concepts": ["differentiation", "power rule", "polynomial"]
        },
        {
            "text": "Prove that the sum of angles in a triangle equals 180°.",
            "type": "long",
            "marks": 5,
            "conceptual": "Medium",
            "bloom": "Understand",
            "length": "Long",
            "time": 10,
            "answer": "Draw a line through one vertex parallel to the opposite side. Using alternate interior angles, we can show that the three angles at the vertex form a straight line (180°). Therefore, sum of angles in triangle = 180°.",
            "concepts": ["parallel lines", "alternate angles", "straight line", "angle sum"]
        }
    ],
    "Biology": [
        {
            "text": "Name the powerhouse of the cell and state its function.",
            "type": "short",
            "marks": 2,
            "conceptual": "Easy",
            "bloom": "Remember",
            "length": "Short",
            "time": 3,
            "answer": "Mitochondria is the powerhouse of the cell. It produces ATP (energy currency) through cellular respiration.",
            "concepts": ["mitochondria", "ATP", "cellular respiration", "energy"]
        },
        {
            "text": "Describe the process of photosynthesis with equation.",
            "type": "long",
            "marks": 6,
            "conceptual": "Medium",
            "bloom": "Understand",
            "length": "Long",
            "time": 15,
            "answer": "Photosynthesis: 6CO₂ + 6H₂O + Light Energy → C₆H₁₂O₆ + 6O₂. Plants convert carbon dioxide and water into glucose using sunlight energy. Occurs in chloroplasts, involves light-dependent and light-independent reactions.",
            "concepts": ["photosynthesis", "chlorophyll", "glucose", "carbon dioxide", "oxygen"]
        },
        {
            "text": "Compare and contrast mitosis and meiosis.",
            "type": "descriptive",
            "marks": 8,
            "conceptual": "Hard",
            "bloom": "Analyze",
            "length": "Long",
            "time": 18,
            "answer": "Mitosis: One division, 2 identical daughter cells, diploid, somatic cells, no crossing over. Meiosis: Two divisions, 4 non-identical cells, haploid, gametes, crossing over occurs. Both involve chromosome condensation and spindle formation.",
            "concepts": ["mitosis", "meiosis", "cell division", "chromosomes", "diploid", "haploid"]
        }
    ],
    "default": [
        {
            "text": "Explain the concept of supervised learning with a suitable example.",
            "type": "short",
            "marks": 4,
            "conceptual": "Easy",
            "bloom": "Understand",
            "length": "Short",
            "time": 7,
            "answer": "Supervised learning is a type of ML where the model is trained on labeled data. The algorithm learns a mapping from inputs to outputs. Example: Email spam detection where emails are labeled as spam/not-spam.",
            "concepts": ["supervised learning", "labeled data", "training", "classification"]
        },
        {
            "text": "Describe the architecture of a Convolutional Neural Network (CNN) and its applications.",
            "type": "long",
            "marks": 6,
            "conceptual": "Medium",
            "bloom": "Understand",
            "length": "Long",
            "time": 14,
            "answer": "CNN consists of convolutional layers (feature extraction), pooling layers (dimensionality reduction), and fully connected layers (classification). Applications include image recognition, object detection, and medical imaging.",
            "concepts": ["CNN", "convolution", "pooling", "feature extraction", "image recognition"]
        },
        {
            "text": "Differentiate between overfitting and underfitting in machine learning models.",
            "type": "short",
            "marks": 4,
            "conceptual": "Medium",
            "bloom": "Analyze",
            "length": "Medium",
            "time": 8,
            "answer": "Overfitting: model learns noise in training data, performs well on training but poorly on test data. Underfitting: model is too simple, performs poorly on both. Solutions include regularization, cross-validation, and adjusting model complexity.",
            "concepts": ["overfitting", "underfitting", "bias-variance tradeoff", "regularization"]
        },
        {
            "text": "What is backpropagation? Explain its role in training neural networks.",
            "type": "long",
            "marks": 6,
            "conceptual": "Hard",
            "bloom": "Apply",
            "length": "Long",
            "time": 15,
            "answer": "Backpropagation computes gradients of the loss function w.r.t. each weight by applying the chain rule. It propagates errors backward from output to input layers, updating weights via gradient descent to minimize loss.",
            "concepts": ["backpropagation", "gradient descent", "chain rule", "loss function", "weight update"]
        },
        {
            "text": "Define precision, recall, and F1-score. When would you prefer one over the other?",
            "type": "short",
            "marks": 4,
            "conceptual": "Medium",
            "bloom": "Evaluate",
            "length": "Medium",
            "time": 9,
            "answer": "Precision = TP/(TP+FP), measures exactness. Recall = TP/(TP+FN), measures completeness. F1 = harmonic mean of both. Prefer recall in medical diagnosis (minimize false negatives), precision in spam detection (minimize false positives).",
            "concepts": ["precision", "recall", "F1-score", "confusion matrix"]
        },
        {
            "text": "Explain the vanishing gradient problem and how modern architectures address it.",
            "type": "descriptive",
            "marks": 8,
            "conceptual": "Hard",
            "bloom": "Analyze",
            "length": "Long",
            "time": 18,
            "answer": "In deep networks, gradients shrink exponentially during backpropagation through layers with sigmoid/tanh activations, making early layers learn very slowly. Solutions: ReLU activation, residual connections (ResNets), batch normalization, LSTM/GRU for RNNs.",
            "concepts": ["vanishing gradient", "ReLU", "residual connections", "batch normalization"]
        },
        {
            "text": "What is the role of an activation function in a neural network? Compare ReLU and Sigmoid.",
            "type": "short",
            "marks": 3,
            "conceptual": "Easy",
            "bloom": "Remember",
            "length": "Short",
            "time": 5,
            "answer": "Activation functions introduce non-linearity. ReLU: f(x)=max(0,x), avoids vanishing gradient, computationally efficient. Sigmoid: f(x)=1/(1+e^-x), outputs 0-1, suffers from vanishing gradient.",
            "concepts": ["activation function", "ReLU", "sigmoid", "non-linearity"]
        },
        {
            "text": "Design a recommendation system for an e-commerce platform. Discuss collaborative vs content-based filtering.",
            "type": "descriptive",
            "marks": 8,
            "conceptual": "Hard",
            "bloom": "Create",
            "length": "Long",
            "time": 20,
            "answer": "Collaborative filtering uses user-item interactions (user-based or item-based). Content-based uses item features matched to user preferences. Hybrid combines both. System needs: data collection, preprocessing, model training, real-time serving.",
            "concepts": ["recommendation system", "collaborative filtering", "content-based", "hybrid"]
        },
        {
            "text": "Explain the concept of transfer learning with a practical application.",
            "type": "short",
            "marks": 4,
            "conceptual": "Medium",
            "bloom": "Apply",
            "length": "Medium",
            "time": 8,
            "answer": "Transfer learning reuses a pre-trained model (e.g. ImageNet-trained ResNet) for a new task by fine-tuning final layers. Example: Using pre-trained BERT for sentiment analysis with a custom classification head.",
            "concepts": ["transfer learning", "pre-training", "fine-tuning", "domain adaptation"]
        },
        {
            "text": "What is a Generative Adversarial Network? Explain the roles of Generator and Discriminator.",
            "type": "long",
            "marks": 6,
            "conceptual": "Hard",
            "bloom": "Understand",
            "length": "Long",
            "time": 14,
            "answer": "GAN consists of two networks: Generator creates fake data, Discriminator distinguishes real from fake. They compete in a minimax game. Generator improves until its outputs are indistinguishable from real data. Applications: image generation, data augmentation.",
            "concepts": ["GAN", "generator", "discriminator", "adversarial training"]
        },
    ]
}


def generate_mock_questions(subject: str, topics: list, num_questions: int, difficulty_ratio: dict):
    """Generate mock questions based on subject and parameters."""
    subject_data = SAMPLE_QUESTIONS.get(subject, SAMPLE_QUESTIONS["default"])
    
    # Build pool: use all available questions, shuffle to avoid repetition
    pool = list(subject_data)
    random.shuffle(pool)
    
    # If we need more questions than the pool, cycle through
    selected = []
    for i in range(num_questions):
        selected.append(pool[i % len(pool)])
    
    # Calculate number of questions per difficulty
    easy_count = int(num_questions * difficulty_ratio.easy / 100)
    medium_count = int(num_questions * difficulty_ratio.medium / 100)
    hard_count = num_questions - easy_count - medium_count
    
    difficulties = (["Easy"] * easy_count + 
                   ["Medium"] * medium_count + 
                   ["Hard"] * hard_count)
    
    random.shuffle(difficulties)
    
    questions = []
    for i in range(num_questions):
        base_q = selected[i]
        target_difficulty = difficulties[i]
        
        # Adjust marks based on difficulty
        if target_difficulty == "Easy":
            marks = random.choice([2, 3, 4])
        elif target_difficulty == "Medium":
            marks = random.choice([4, 5, 6])
        else:
            marks = random.choice([6, 7, 8])
        
        question = {
            "question_number": i + 1,
            "question_text": base_q["text"],
            "question_type": base_q["type"],
            "marks": marks,
            "difficulty": {
                "conceptual": target_difficulty,
                "bloom_level": base_q["bloom"],
                "length_category": base_q["length"],
                "estimated_time_minutes": base_q["time"]
            },
            "model_answer": base_q["answer"],
            "key_concepts": base_q["concepts"]
        }
        questions.append(question)
    
    return questions

