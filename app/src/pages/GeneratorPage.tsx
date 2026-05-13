import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, X, ChevronRight, Download, BarChart3, Loader2, CheckCircle } from 'lucide-react';
import { useGenerator } from '@/hooks/useGenerator';
import { Navbar } from '@/components/layout/Navbar';
import type { GeneratorFormData, QuestionType } from '@/types';
import { QuestionCard } from '@/components/generator/QuestionCard';
import { BloomsChart } from '@/components/generator/BloomsChart';

const GRADE_LEVELS = ['MU'];
const QUESTION_TYPES: { value: QuestionType; label: string }[] = [
  { value: 'mcq', label: 'MCQ' },
  { value: 'short', label: 'SHORT ANSWER' },
  { value: 'long', label: 'LONG ANSWER' },
  { value: 'descriptive', label: 'DESCRIPTIVE' },
];

export function GeneratorPage() {
  const navigate = useNavigate();
  const { paper, loading, error, generate } = useGenerator();
  
  const [step, setStep] = useState(1);
  const [subject, setSubject] = useState('');
  const [gradeLevel, setGradeLevel] = useState('MU');
  const [topics, setTopics] = useState<string[]>([]);
  const [newTopic, setNewTopic] = useState('');
  const [totalMarks, setTotalMarks] = useState(100);
  const [duration, setDuration] = useState(180);
  const [numQuestions, setNumQuestions] = useState(10);
  const [selectedTypes, setSelectedTypes] = useState<QuestionType[]>(['short', 'long']);
  const [difficultyRatio, setDifficultyRatio] = useState({ easy: 30, medium: 50, hard: 20 });
  const [showSuccess, setShowSuccess] = useState(false);

  const addTopic = () => {
    if (newTopic.trim() && !topics.includes(newTopic.trim())) {
      setTopics([...topics, newTopic.trim()]);
      setNewTopic('');
    }
  };

  const removeTopic = (topic: string) => {
    setTopics(topics.filter((t) => t !== topic));
  };

  const toggleQuestionType = (type: QuestionType) => {
    if (selectedTypes.includes(type)) {
      setSelectedTypes(selectedTypes.filter((t) => t !== type));
    } else {
      setSelectedTypes([...selectedTypes, type]);
    }
  };

  const handleGenerate = async () => {
    const formData: GeneratorFormData = {
      subject,
      topics,
      total_marks: totalMarks,
      exam_duration_minutes: duration,
      question_types: selectedTypes,
      difficulty_ratio: difficultyRatio,
      num_questions: numQuestions,
      grade_level: gradeLevel,
    };
    try {
      await generate(formData);
      setShowSuccess(true);
      setTimeout(() => setShowSuccess(false), 4000);
    } catch {
      // error is already handled in hook
    }
  };

  const difficultyTotal = difficultyRatio.easy + difficultyRatio.medium + difficultyRatio.hard;
  const canProceedStep1 = subject && gradeLevel && topics.length > 0;
  const canProceedStep2 = selectedTypes.length > 0;

  return (
    <div className="min-h-screen bg-bg">
      <Navbar />

      {/* Success Toast */}
      {showSuccess && (
        <div className="fixed top-20 right-6 z-50 bg-green border-[3px] border-ink shadow-brutal-lg p-4 flex items-center gap-3 animate-slide-in-right">
          <CheckCircle className="w-5 h-5 text-ink" />
          <span className="font-mono text-sm text-ink">Paper generated successfully!</span>
        </div>
      )}

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Step Indicator */}
        {!paper && (
          <div className="flex items-center justify-center gap-4 mb-8">
            {[
              { num: '01', label: 'SUBJECT' },
              { num: '02', label: 'CONFIG' },
              { num: '03', label: 'GENERATE' },
            ].map((s, i) => (
              <div key={s.num} className="flex items-center gap-4">
                <button
                  onClick={() => {
                    if (i + 1 < step) setStep(i + 1);
                  }}
                  className={`px-4 py-2 border-[3px] border-ink font-mono text-sm transition-all duration-200 ${
                    step === i + 1
                      ? 'bg-yellow scale-105 shadow-brutal'
                      : step > i + 1
                      ? 'bg-green'
                      : 'bg-white'
                  }`}
                >
                  {s.num} {s.label}
                </button>
                {i < 2 && <div className="w-12 h-[3px] bg-ink" />}
              </div>
            ))}
          </div>
        )}

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Left Panel - Form */}
          {!paper && (
            <div className="card-brutal animate-fade-in-up">
              {step === 1 && (
                <div className="space-y-6">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="bg-yellow text-ink font-display text-lg px-3 py-1 border-[2px] border-ink">01</span>
                    <h3 className="font-display text-2xl">SUBJECT DETAILS</h3>
                  </div>
                  
                  <div>
                    <label className="mono-label text-ink/70 block mb-2">SUBJECT NAME</label>
                    <input
                      id="subject-input"
                      type="text"
                      value={subject}
                      onChange={(e) => setSubject(e.target.value)}
                      placeholder="e.g., Physics, Mathematics, Chemistry"
                      className="input-brutal"
                    />
                  </div>

                  <div>
                    <label className="mono-label text-ink/70 block mb-2">GRADE / LEVEL</label>
                    <select
                      id="grade-select"
                      value={gradeLevel}
                      onChange={(e) => setGradeLevel(e.target.value)}
                      className="input-brutal cursor-pointer"
                    >
                      <option value="">Select grade level</option>
                      {GRADE_LEVELS.map((g) => (
                        <option key={g} value={g}>{g}</option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="mono-label text-ink/70 block mb-2">
                      TOPICS ({topics.length} added)
                    </label>
                    <div className="flex gap-2 mb-3">
                      <input
                        id="topic-input"
                        type="text"
                        value={newTopic}
                        onChange={(e) => setNewTopic(e.target.value)}
                        onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), addTopic())}
                        placeholder="e.g., Newton's Laws, Thermodynamics"
                        className="input-brutal flex-1"
                      />
                      <button onClick={addTopic} className="btn-yellow px-4">
                        <Plus className="w-5 h-5" />
                      </button>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {topics.map((topic) => (
                        <span
                          key={topic}
                          className="inline-flex items-center gap-2 bg-ink text-bg px-3 py-1 font-mono text-xs group hover:bg-pink transition-colors"
                        >
                          {topic}
                          <button onClick={() => removeTopic(topic)} className="hover:scale-125 transition-transform">
                            <X className="w-3 h-3" />
                          </button>
                        </span>
                      ))}
                    </div>
                  </div>

                  <button
                    id="step1-next"
                    onClick={() => setStep(2)}
                    disabled={!canProceedStep1}
                    className="btn-yellow w-full flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    NEXT <ChevronRight className="w-4 h-4" />
                  </button>
                </div>
              )}

              {step === 2 && (
                <div className="space-y-6">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="bg-yellow text-ink font-display text-lg px-3 py-1 border-[2px] border-ink">02</span>
                    <h3 className="font-display text-2xl">CONFIGURATION</h3>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="mono-label text-ink/70 block mb-2">TOTAL MARKS</label>
                      <input
                        id="total-marks-input"
                        type="number"
                        value={totalMarks}
                        onChange={(e) => setTotalMarks(Number(e.target.value))}
                        className="input-brutal"
                        min={10}
                        max={200}
                      />
                    </div>
                    <div>
                      <label className="mono-label text-ink/70 block mb-2">DURATION (MIN)</label>
                      <input
                        id="duration-input"
                        type="number"
                        value={duration}
                        onChange={(e) => setDuration(Number(e.target.value))}
                        className="input-brutal"
                        min={30}
                        max={300}
                      />
                    </div>
                  </div>

                  <div>
                    <label className="mono-label text-ink/70 block mb-2">
                      NUMBER OF QUESTIONS: <span className="text-ink font-display text-lg">{numQuestions}</span>
                    </label>
                    <input
                      type="range"
                      value={numQuestions}
                      onChange={(e) => setNumQuestions(Number(e.target.value))}
                      className="w-full accent-ink"
                      min={5}
                      max={50}
                    />
                    <div className="flex justify-between mono-label text-ink/40 text-[10px] mt-1">
                      <span>5</span>
                      <span>50</span>
                    </div>
                  </div>

                  <div>
                    <label className="mono-label text-ink/70 block mb-3">
                      DIFFICULTY RATIO 
                      <span className={`ml-2 ${difficultyTotal === 100 ? 'text-green' : 'text-pink'}`}>
                        ({difficultyTotal}%)
                      </span>
                    </label>
                    <div className="space-y-3">
                      {(['easy', 'medium', 'hard'] as const).map((level) => (
                        <div key={level} className="flex items-center gap-4">
                          <span className={`mono-label w-16 uppercase px-2 py-0.5 border-[2px] border-ink text-center text-[10px] ${
                            level === 'easy' ? 'bg-green' : level === 'medium' ? 'bg-yellow' : 'bg-pink text-white'
                          }`}>{level}</span>
                          <input
                            type="range"
                            value={difficultyRatio[level]}
                            onChange={(e) => {
                              const newRatio = { ...difficultyRatio, [level]: Number(e.target.value) };
                              setDifficultyRatio(newRatio);
                            }}
                            className={`flex-1 ${level === 'easy' ? 'accent-green' : level === 'medium' ? 'accent-yellow' : 'accent-pink'}`}
                            min={0}
                            max={100}
                          />
                          <span className="mono-label w-12 text-right">{difficultyRatio[level]}%</span>
                        </div>
                      ))}
                    </div>
                    {/* Live preview bar */}
                    <div className="flex h-3 border-[2px] border-ink mt-3 overflow-hidden">
                      <div className="bg-green transition-all duration-300" style={{ width: `${difficultyRatio.easy}%` }} />
                      <div className="bg-yellow transition-all duration-300" style={{ width: `${difficultyRatio.medium}%` }} />
                      <div className="bg-pink transition-all duration-300" style={{ width: `${difficultyRatio.hard}%` }} />
                    </div>
                  </div>

                  <div>
                    <label className="mono-label text-ink/70 block mb-3">QUESTION TYPES</label>
                    <div className="grid grid-cols-2 gap-3">
                      {QUESTION_TYPES.map((type) => (
                        <button
                          key={type.value}
                          onClick={() => toggleQuestionType(type.value)}
                          className={`p-4 border-[3px] border-ink text-left transition-all duration-150 ${
                            selectedTypes.includes(type.value) 
                              ? 'bg-yellow shadow-brutal scale-[1.02]' 
                              : 'bg-white hover:bg-bg'
                          }`}
                        >
                          <div className="flex items-center justify-between">
                            <span className="font-mono text-sm">{type.label}</span>
                            {selectedTypes.includes(type.value) && (
                              <span className="text-lg animate-scale-in">✓</span>
                            )}
                          </div>
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="flex gap-3">
                    <button onClick={() => setStep(1)} className="btn-ghost flex-1">
                      BACK
                    </button>
                    <button
                      id="step2-next"
                      onClick={() => setStep(3)}
                      disabled={!canProceedStep2}
                      className="btn-yellow flex-1 flex items-center justify-center gap-2 disabled:opacity-50"
                    >
                      NEXT <ChevronRight className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              )}

              {step === 3 && (
                <div className="space-y-6">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="bg-yellow text-ink font-display text-lg px-3 py-1 border-[2px] border-ink">03</span>
                    <h3 className="font-display text-2xl">REVIEW & GENERATE</h3>
                  </div>

                  <div className="bg-ink text-bg p-6 border-[3px] border-ink">
                    <h3 className="mono-label text-bg/60 mb-4">// SUMMARY</h3>
                    <div className="space-y-2 font-mono text-sm">
                      {[
                        ['Subject', subject],
                        ['Grade', gradeLevel],
                        ['Topics', `${topics.length} selected`],
                        ['Total Marks', totalMarks],
                        ['Duration', `${duration} min`],
                        ['Questions', numQuestions],
                        ['Types', selectedTypes.join(', ')],
                        ['Difficulty', `E:${difficultyRatio.easy}% M:${difficultyRatio.medium}% H:${difficultyRatio.hard}%`],
                      ].map(([label, value]) => (
                        <div key={label as string} className="flex justify-between">
                          <span className="text-bg/60">{label}:</span>
                          <span>{value}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  <button
                    id="generate-button"
                    onClick={handleGenerate}
                    disabled={loading}
                    className="w-full bg-yellow border-[3px] border-ink shadow-brutal font-display text-2xl py-4 hover:shadow-brutal-md transition-all duration-150 disabled:opacity-50 active:translate-y-[2px] active:shadow-none"
                  >
                    {loading ? (
                      <span className="flex items-center justify-center gap-3">
                        <Loader2 className="w-6 h-6 animate-spin" />
                        GENERATING...
                      </span>
                    ) : (
                      'GENERATE PAPER'
                    )}
                  </button>

                  <div className="mono-label text-ink/40 text-center">
                    // Powered by Gemini AI + Local ML Models
                  </div>

                  {error && (
                    <div className="bg-pink text-white p-4 border-[3px] border-ink font-mono text-sm animate-shake">
                      {error}
                    </div>
                  )}

                  <button onClick={() => setStep(2)} className="btn-ghost w-full">
                    BACK TO CONFIG
                  </button>
                </div>
              )}
            </div>
          )}

          {/* Right Panel - Output */}
          <div className={paper ? 'lg:col-span-2' : ''}>
            {!paper ? (
              <div className="border-[3px] border-dashed border-ink/30 p-12 text-center">
                <div className="mono-label text-ink/40 mb-4">// YOUR PAPER WILL APPEAR HERE</div>
                <div className="w-4 h-8 bg-ink/20 mx-auto animate-pulse" />
              </div>
            ) : (
              <div className="space-y-6 animate-fade-in-up">
                {/* Paper Header */}
                <div className="bg-ink text-bg p-6 border-[3px] border-ink">
                  <h2 className="font-display text-3xl mb-4">{paper.paper_title}</h2>
                  <div className="flex flex-wrap gap-4 font-mono text-sm">
                    <span>Subject: {paper.subject}</span>
                    <span>|</span>
                    <span>Marks: {paper.total_marks}</span>
                    <span>|</span>
                    <span>Duration: {paper.duration_minutes} min</span>
                    <span className="text-yellow ml-auto">// AI-GENERATED</span>
                  </div>
                </div>

                {/* Analytics Strip */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="card-brutal text-center">
                    <div className="mono-label text-ink/60 mb-2">AVG DIFFICULTY</div>
                    <div className="font-display text-2xl">
                      {paper.analytics.avg_difficulty_score.toFixed(1)}
                    </div>
                    <div className="w-full h-2 bg-ink/10 mt-2">
                      <div
                        className="h-full bg-yellow transition-all duration-500"
                        style={{ width: `${(paper.analytics.avg_difficulty_score / 3) * 100}%` }}
                      />
                    </div>
                  </div>
                  <div className="card-brutal text-center">
                    <div className="mono-label text-ink/60 mb-2">BLOOM'S SPREAD</div>
                    <BloomsChart data={paper.analytics.bloom_distribution} compact />
                  </div>
                  <div className="card-brutal text-center">
                    <div className="mono-label text-ink/60 mb-2">EST. TIME</div>
                    <div className="font-display text-2xl">
                      {paper.analytics.total_estimated_time}m
                    </div>
                  </div>
                  <div className="card-brutal text-center">
                    <div className="mono-label text-ink/60 mb-2">LENGTH MIX</div>
                    <div className="flex h-4 border-[2px] border-ink">
                      {Object.entries(paper.analytics.length_distribution).map(([key, val], i) => (
                        <div
                          key={key}
                          className={`${i === 0 ? 'bg-green' : i === 1 ? 'bg-yellow' : 'bg-pink'} transition-all duration-500`}
                          style={{ width: `${(val / paper.questions.length) * 100}%` }}
                        />
                      ))}
                    </div>
                  </div>
                </div>

                {/* Questions */}
                <div className="space-y-4">
                  {paper.questions.map((q, i) => (
                    <div key={q.question_number} className="animate-fade-in-up" style={{ animationDelay: `${i * 50}ms` }}>
                      <QuestionCard question={q} />
                    </div>
                  ))}
                </div>

                {/* Bloom's Chart */}
                <div className="card-brutal">
                  <h3 className="font-display text-2xl mb-4">BLOOM'S TAXONOMY DISTRIBUTION</h3>
                  <BloomsChart data={paper.analytics.bloom_distribution} />
                </div>

                {/* Actions */}
                <div className="flex gap-4">
                  <button
                    onClick={() => window.print()}
                    className="btn-dark flex items-center gap-2"
                  >
                    <Download className="w-4 h-4" />
                    DOWNLOAD PDF
                  </button>
                  <button
                    onClick={() => navigate('/analyse')}
                    className="btn-cyan flex items-center gap-2"
                  >
                    <BarChart3 className="w-4 h-4" />
                    ANALYSE THIS PAPER
                  </button>
                  <button
                    onClick={() => navigate('/evaluate')}
                    className="btn-yellow flex items-center gap-2"
                  >
                    EVALUATE ANSWERS
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
