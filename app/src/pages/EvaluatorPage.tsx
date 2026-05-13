import { useState, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ChevronDown,
  ChevronUp,
  AlertTriangle,
  CheckCircle,
  XCircle,
  ArrowRight,
  RotateCcw,
  Upload,
  FileText,
  Sparkles,
  Loader2,
} from 'lucide-react';
import { useStore } from '@/store/useStore';
import { useEvaluator } from '@/hooks/useEvaluator';
import type { ParsedQuestion } from '@/hooks/useEvaluator';
import { Navbar } from '@/components/layout/Navbar';
import type { AnswerSubmission } from '@/types';

export function EvaluatorPage() {
  const navigate = useNavigate();
  const { result, parsedPaper, loading, parsing, error, parsePdf, evaluate, evaluatePdf, clearResult } = useEvaluator();
  const { generatedPaper } = useStore();

  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [expandedQuestions, setExpandedQuestions] = useState<number[]>([]);
  const [scoreRevealed, setScoreRevealed] = useState(false);
  const [pdfFile, setPdfFile] = useState<File | null>(null);
  const [answerPdf, setAnswerPdf] = useState<File | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const [mode, setMode] = useState<'upload' | 'questions' | null>(null);

  // Questions from either: parsed PDF > generated paper > none
  const questions: ParsedQuestion[] = useMemo(() => {
    let raw: ParsedQuestion[] = [];
    if (parsedPaper?.questions?.length) {
      raw = parsedPaper.questions;
    } else if (generatedPaper?.questions?.length) {
      raw = generatedPaper.questions.map((q, i) => ({
        question_number: i + 1,
        question_text: q.question_text,
        marks: q.marks,
        length_category: q.difficulty?.length_category || 'Medium',
        model_answer: q.model_answer || '',
      }));
    }
    // Deduplicate by question_number — keep first occurrence
    const seen = new Set<number>();
    return raw.filter((q) => {
      if (seen.has(q.question_number)) return false;
      seen.add(q.question_number);
      return true;
    });
  }, [parsedPaper, generatedPaper]);

  const paperTitle = parsedPaper?.paper_title || generatedPaper?.paper_title || 'Question Paper';

  const handlePdfUpload = async () => {
    if (!pdfFile) return;
    try {
      const result = await parsePdf(pdfFile);
      if (result?.questions?.length) {
        setMode('questions');
        // Expand all questions by default
        setExpandedQuestions(result.questions.map((q: ParsedQuestion) => q.question_number));
      }
    } catch {
      // error is set in the hook
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    const file = e.dataTransfer.files?.[0];
    if (file && (file.type === 'application/pdf' || file.name.endsWith('.pdf') || file.name.endsWith('.pptx'))) {
      setPdfFile(file);
    }
  };

  const toggleQuestion = (num: number) => {
    setExpandedQuestions((prev) =>
      prev.includes(num) ? prev.filter((n) => n !== num) : [...prev, num]
    );
  };

  const expandAll = () => {
    setExpandedQuestions(questions.map((q) => q.question_number));
  };

  const collapseAll = () => {
    setExpandedQuestions([]);
  };

  const handleAnswerChange = (num: number, value: string) => {
    setAnswers((prev) => ({ ...prev, [num]: value }));
  };

  const handleEvaluate = async () => {
    const submissions: AnswerSubmission[] = questions.map((q) => ({
      question_number: q.question_number,
      question_text: q.question_text,
      marks: q.marks,
      length_category: (q.length_category || 'Medium') as 'Short' | 'Medium' | 'Long',
      model_answer: q.model_answer || '',
      student_answer: answers[q.question_number] || '',
    }));

    await evaluate({ submissions });
    setTimeout(() => setScoreRevealed(true), 300);
  };

  const handleEvaluatePdf = async () => {
    if (!pdfFile || !answerPdf) return;
    await evaluatePdf(pdfFile, answerPdf);
    setTimeout(() => setScoreRevealed(true), 300);
  };

  const handleReset = () => {
    clearResult();
    setAnswers({});
    setExpandedQuestions([]);
    setScoreRevealed(false);
    setPdfFile(null);
    setAnswerPdf(null);
    setMode(null);
  };

  const getPerformanceColor = (level: string) => {
    switch (level) {
      case 'Excellent': return 'bg-green';
      case 'Good': return 'bg-yellow';
      case 'Average': return 'bg-orange';
      default: return 'bg-pink';
    }
  };

  const answeredCount = questions.filter((q) => answers[q.question_number]?.trim()).length;
  const allAnswered = answeredCount === questions.length && questions.length > 0;

  // ── RESULTS VIEW ──────────────────────────────────────────────────────────
  if (result) {
    return (
      <div className="min-h-screen bg-bg">
        <Navbar />
        <div className="max-w-4xl mx-auto px-6 py-8">
          <div className="space-y-6 animate-fade-in-up">
            {/* Score Summary Banner */}
            <div className={`${getPerformanceColor(result.performance_level)} border-[4px] border-ink p-8 text-center ${scoreRevealed ? 'animate-scale-in' : ''}`}>
              <div className="mono-label text-ink/70 mb-2">// OVERALL PERFORMANCE</div>
              <div className="font-display text-7xl md:text-8xl mb-2">
                {result.overall_percentage}%
              </div>
              <div className="font-display text-3xl mb-4">[{result.performance_level.toUpperCase()}]</div>
              <div className="font-mono text-lg">
                {result.total_marks_awarded} / {result.total_max_marks} MARKS
              </div>
            </div>

            {/* Summary */}
            <div className="card-brutal">
              <div className="mono-label text-ink/60 mb-2">// SUMMARY</div>
              <p className="body-md">{result.summary}</p>
            </div>

            {/* Feedback Cards */}
            <div className="space-y-4">
              <h3 className="font-display text-2xl">DETAILED FEEDBACK</h3>
              {result.feedbacks.map((fb, i) => (
                <div
                  key={`fb-${i}`}
                  className="card-brutal animate-fade-in-up"
                  style={{ animationDelay: `${i * 80}ms` }}
                >
                  {/* Header */}
                  <div className="flex items-center justify-between mb-4">
                    <span className="font-display text-xl">Q.{fb.question_number}</span>
                    <div className="flex items-center gap-3">
                      <span className="font-mono text-lg">
                        {fb.marks_awarded} / {fb.max_marks}
                      </span>
                      <span
                        className={`badge-${
                          fb.percentage >= 80 ? 'easy' : fb.percentage >= 50 ? 'medium' : 'hard'
                        }`}
                      >
                        {fb.percentage}%
                      </span>
                    </div>
                  </div>

                  {/* Score bar */}
                  <div className="progress-brutal mb-4">
                    <div
                      className={`progress-brutal-fill ${
                        fb.percentage >= 80 ? 'bg-green' : fb.percentage >= 50 ? 'bg-yellow' : 'bg-pink'
                      }`}
                      style={{ width: `${fb.percentage}%` }}
                    />
                  </div>

                  {/* Length Warning */}
                  {fb.length_warning && (
                    <div className="bg-pink/10 border-[2px] border-pink p-3 mb-4 flex items-center gap-3">
                      <AlertTriangle className="w-5 h-5 text-pink flex-shrink-0" />
                      <span className="font-mono text-sm text-pink">{fb.length_warning}</span>
                    </div>
                  )}

                  {/* Feedback */}
                  <div className="mb-4">
                    <span className="mono-label text-ink/60 block mb-2">FEEDBACK:</span>
                    <p className="body-md">{fb.feedback}</p>
                  </div>

                  {/* Missing Concepts */}
                  {fb.missing_concepts.length > 0 && (
                    <div className="mb-4">
                      <span className="mono-label text-ink/60 block mb-2">MISSING CONCEPTS:</span>
                      <div className="flex flex-wrap gap-2">
                        {fb.missing_concepts.map((concept, ci) => (
                          <span key={ci} className="flex items-center gap-1 text-pink font-mono text-xs border border-pink/30 px-2 py-1">
                            <XCircle className="w-3 h-3" /> {concept}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Improvement Tips */}
                  <div>
                    <span className="mono-label text-ink/60 block mb-2">IMPROVEMENT TIPS:</span>
                    <p className="body-md flex items-start gap-2">
                      <CheckCircle className="w-4 h-4 text-green flex-shrink-0 mt-1" />
                      {fb.improvement_tips}
                    </p>
                  </div>
                </div>
              ))}
            </div>

            {/* Actions */}
            <div className="flex gap-4">
              <button
                onClick={handleReset}
                className="btn-yellow flex-1 py-4 font-display text-xl flex items-center justify-center gap-2"
              >
                <RotateCcw className="w-5 h-5" />
                EVALUATE AGAIN
              </button>
              <button
                onClick={() => navigate('/generate')}
                className="btn-ghost py-4 px-8 flex items-center justify-center gap-2"
              >
                NEW PAPER
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // ── QUESTIONS VIEW (after PDF parsed or generated paper available) ─────────
  if (mode === 'questions' && questions.length > 0) {
    return (
      <div className="min-h-screen bg-bg">
        <Navbar />
        <div className="max-w-4xl mx-auto px-6 py-8">
          {/* Header */}
          <div className="text-center mb-8 animate-fade-in-up">
            <h1 className="font-display text-4xl md:text-5xl mb-2">{paperTitle}</h1>
            <div className="mono-label text-ink/60 mb-4">
              // {questions.length} QUESTIONS EXTRACTED
              {parsedPaper?.source === 'llm' && ' VIA AI'}
              {parsedPaper?.source === 'regex' && ' VIA PATTERN MATCHING'}
            </div>
            <div className="inline-flex items-center gap-2 px-4 py-2 border-[2px] border-ink text-sm font-mono bg-green">
              <CheckCircle className="w-4 h-4" />
              {questions.length} questions ready — answer all to evaluate
            </div>
          </div>

          {/* Progress Bar */}
          <div className="mb-6 animate-fade-in-up stagger-2">
            <div className="flex justify-between items-center mb-2">
              <span className="mono-label text-ink/60">PROGRESS</span>
              <span className="mono-label text-ink/60">{answeredCount} / {questions.length} ANSWERED</span>
            </div>
            <div className="progress-brutal">
              <div
                className="progress-brutal-fill bg-yellow transition-all duration-300"
                style={{ width: `${(answeredCount / questions.length) * 100}%` }}
              />
            </div>
          </div>

          {/* Expand/Collapse Controls */}
          <div className="flex gap-3 mb-4">
            <button onClick={expandAll} className="btn-ghost text-xs py-1 px-3">
              EXPAND ALL
            </button>
            <button onClick={collapseAll} className="btn-ghost text-xs py-1 px-3">
              COLLAPSE ALL
            </button>
          </div>

          {/* Question Cards */}
          <div className="space-y-4">
            {questions.map((q, i) => (
              <div
                key={`eq-${i}`}
                className="card-brutal animate-fade-in-up"
                style={{ animationDelay: `${i * 40}ms` }}
              >
                {/* Question Header */}
                <button
                  onClick={() => toggleQuestion(q.question_number)}
                  className="w-full flex items-start justify-between text-left"
                >
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <span className="font-display text-xl">Q.{q.question_number}</span>
                      <span className="badge-bloom">{q.marks} MARKS</span>
                      <span className="badge-length">{q.length_category || 'Medium'}</span>
                      {answers[q.question_number]?.trim() && (
                        <CheckCircle className="w-4 h-4 text-green" />
                      )}
                    </div>
                    <p className="body-md text-ink/80">{q.question_text}</p>
                  </div>
                  {expandedQuestions.includes(q.question_number) ? (
                    <ChevronUp className="w-6 h-6 text-ink/60 flex-shrink-0 ml-3" />
                  ) : (
                    <ChevronDown className="w-6 h-6 text-ink/60 flex-shrink-0 ml-3" />
                  )}
                </button>

                {/* Answer Input */}
                {expandedQuestions.includes(q.question_number) && (
                  <div className="mt-4 pt-4 border-t-[2px] border-ink/20">
                    <div className="flex justify-between items-center mb-2">
                      <label className="mono-label text-ink/60">YOUR ANSWER:</label>
                      {answers[q.question_number] && (
                        <span className="mono-label text-ink/40 text-[10px]">
                          {answers[q.question_number].split(/\s+/).filter(Boolean).length} words
                        </span>
                      )}
                    </div>
                    <textarea
                      id={`answer-${q.question_number}`}
                      value={answers[q.question_number] || ''}
                      onChange={(e) => handleAnswerChange(q.question_number, e.target.value)}
                      placeholder="Type your answer here..."
                      className="textarea-brutal h-32"
                    />
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Evaluate Button */}
          <div className="mt-6 space-y-3">
            <button
              id="evaluate-button"
              onClick={handleEvaluate}
              disabled={loading || !allAnswered}
              className="btn-dark w-full py-4 font-display text-xl disabled:opacity-50"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-3">
                  <div className="loader-square border-bg" />
                  EVALUATING...
                </span>
              ) : (
                <span className="flex items-center justify-center gap-2">
                  EVALUATE ALL {questions.length} ANSWERS
                  <ArrowRight className="w-5 h-5" />
                </span>
              )}
            </button>

            {!allAnswered && (
              <p className="text-center mono-label text-ink/50">
                Please answer all {questions.length} questions before evaluating
                ({questions.length - answeredCount} remaining)
              </p>
            )}

            <button
              onClick={handleReset}
              className="btn-ghost w-full py-2 text-sm"
            >
              ← BACK TO UPLOAD
            </button>

            {error && (
              <div className="bg-pink text-white p-4 border-[3px] border-ink font-mono text-sm animate-shake">
                {error}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  // ── UPLOAD VIEW (initial state) ───────────────────────────────────────────
  return (
    <div className="min-h-screen bg-bg">
      <Navbar />
      <div className="max-w-3xl mx-auto px-6 py-8">
        {/* Header */}
        <div className="text-center mb-8 animate-fade-in-up">
          <h1 className="font-display text-5xl md:text-6xl mb-2">ANSWER EVALUATION</h1>
          <div className="mono-label text-ink/60">// UPLOAD PDF → EXTRACT QUESTIONS → EVALUATE ANSWERS</div>
        </div>

        {/* PDF Upload Card */}
        <div className="card-brutal mb-6 animate-fade-in-up stagger-2">
          <h2 className="font-display text-2xl mb-4 flex items-center gap-3">
            <Upload className="w-6 h-6" />
            UPLOAD QUESTION PAPER PDF
          </h2>
          <p className="body-md text-ink/60 mb-4">
            Upload your question paper PDF. AI will extract all questions, marks, and generate model answers automatically.
          </p>

          {/* Drop Zone */}
          <div
            className={`relative border-[3px] border-dashed rounded-lg p-8 text-center transition-all duration-200 cursor-pointer ${
              isDragOver
                ? 'border-cyan bg-cyan/5 scale-[1.01]'
                : pdfFile
                ? 'border-green bg-green/5'
                : 'border-ink/30 hover:border-ink/50'
            }`}
            onDragOver={(e) => { e.preventDefault(); setIsDragOver(true); }}
            onDragLeave={() => setIsDragOver(false)}
            onDrop={handleDrop}
            onClick={() => document.getElementById('pdf-upload-input')?.click()}
          >
            <input
              id="pdf-upload-input"
              type="file"
              accept="application/pdf,.pptx"
              className="hidden"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) setPdfFile(file);
              }}
            />
            {pdfFile ? (
              <div className="flex items-center justify-center gap-3">
                <FileText className="w-8 h-8 text-green" />
                <div>
                  <div className="font-display text-lg">{pdfFile.name}</div>
                  <div className="mono-label text-ink/50 text-xs">
                    {(pdfFile.size / 1024).toFixed(1)} KB — Click to change
                  </div>
                </div>
              </div>
            ) : (
              <div>
                <Upload className="w-12 h-12 mx-auto mb-3 text-ink/30" />
                <div className="font-display text-lg mb-1">DROP PDF HERE OR CLICK TO BROWSE</div>
                <div className="mono-label text-ink/40 text-xs">Supports PDF and PPTX files</div>
              </div>
            )}
          </div>

          {/* Parse Button */}
          <button
            onClick={handlePdfUpload}
            disabled={parsing || !pdfFile}
            className="btn-yellow w-full mt-4 py-4 font-display text-xl disabled:opacity-50"
          >
            {parsing ? (
              <span className="flex items-center justify-center gap-3">
                <Loader2 className="w-5 h-5 animate-spin" />
                EXTRACTING QUESTIONS FROM PDF...
              </span>
            ) : (
              <span className="flex items-center justify-center gap-2">
                <Sparkles className="w-5 h-5" />
                EXTRACT QUESTIONS & START EVALUATION
              </span>
            )}
          </button>
        </div>

        {/* OR: Use Generated Paper */}
        {generatedPaper?.questions?.length ? (
          <div className="card-brutal mb-6 animate-fade-in-up stagger-3">
            <h2 className="font-display text-2xl mb-4 flex items-center gap-3">
              <CheckCircle className="w-6 h-6 text-green" />
              USE GENERATED PAPER
            </h2>
            <p className="body-md text-ink/60 mb-4">
              You have a generated paper with {generatedPaper.questions.length} questions ready for evaluation.
            </p>
            <button
              onClick={() => {
                setMode('questions');
                setExpandedQuestions(
                  generatedPaper.questions.map((q) => q.question_number)
                );
              }}
              className="btn-cyan w-full py-3 font-display text-base"
            >
              EVALUATE GENERATED PAPER ({generatedPaper.questions.length} QUESTIONS)
            </button>
          </div>
        ) : null}

        {/* OR: Upload Both PDFs */}
        <div className="card-brutal mb-6 animate-fade-in-up stagger-3">
          <h2 className="font-display text-xl mb-4 flex items-center gap-3">
            <FileText className="w-5 h-5" />
            OR: UPLOAD QUESTION + ANSWER PDFs
          </h2>
          <p className="body-md text-ink/60 mb-4 text-sm">
            Upload both a question paper and an answer sheet for automatic evaluation.
          </p>
          <div className="grid gap-3">
            <label className="block">
              <span className="mono-label text-ink/70 mb-1 block text-xs">QUESTION PAPER PDF</span>
              <input
                type="file"
                accept="application/pdf,.pptx"
                onChange={(e) => setPdfFile(e.target.files?.[0] ?? null)}
                className="input-brutal w-full text-sm"
              />
            </label>
            <label className="block">
              <span className="mono-label text-ink/70 mb-1 block text-xs">ANSWER SHEET PDF</span>
              <input
                type="file"
                accept="application/pdf,.pptx"
                onChange={(e) => setAnswerPdf(e.target.files?.[0] ?? null)}
                className="input-brutal w-full text-sm"
              />
            </label>
            <button
              onClick={handleEvaluatePdf}
              disabled={loading || !pdfFile || !answerPdf}
              className="btn-dark w-full py-3 font-display text-sm disabled:opacity-50"
            >
              {loading ? 'EVALUATING...' : 'EVALUATE PDF SUBMISSION'}
            </button>
          </div>
        </div>

        {/* Error */}
        {error && (
          <div className="bg-pink text-white p-4 border-[3px] border-ink font-mono text-sm animate-shake mb-6">
            {error}
          </div>
        )}

        {/* How it works */}
        <div className="grid md:grid-cols-3 gap-4 animate-fade-in-up stagger-4">
          {[
            { icon: Upload, title: 'UPLOAD PDF', desc: 'Upload any question paper in PDF format' },
            { icon: Sparkles, title: 'AI EXTRACTS', desc: 'AI parses all questions, marks, and generates model answers' },
            { icon: CheckCircle, title: 'EVALUATE', desc: 'Type your answers and get AI-powered feedback' },
          ].map((item) => (
            <div key={item.title} className="card-brutal text-center group hover:bg-bg transition-colors">
              <item.icon className="w-8 h-8 mx-auto mb-3 text-ink group-hover:text-yellow transition-colors" />
              <h3 className="font-display text-lg mb-2">{item.title}</h3>
              <p className="body-md text-ink/70 text-sm">{item.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
