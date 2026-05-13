from pypdf import PdfReader
from io import BytesIO
from app.services.evaluation_service import parse_question_paper_text

with open(r'c:\Users\Abcom\LLMPrototype\testpdf\practicing_question_honors.pdf', 'rb') as f:
    reader = PdfReader(BytesIO(f.read()))
    full_text = ''
    for page in reader.pages:
        t = page.extract_text()
        if t:
            full_text += t + '\n'

questions = parse_question_paper_text(full_text)
print(f"Found {len(questions)} questions")
for q in questions[:15]:
    text_preview = q["text"][:90]
    print(f"  Q{q['number']}: {text_preview}... [{q['marks']} marks]")
