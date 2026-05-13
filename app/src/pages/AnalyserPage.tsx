import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertTriangle, BarChart3, Clock, BookOpen, FileText, ArrowRight } from 'lucide-react';
import { useAnalyser } from '@/hooks/useAnalyser';
import { Navbar } from '@/components/layout/Navbar';
import { DifficultyGrid } from '@/components/analyser/DifficultyGrid';
import { TimeLoadChart } from '@/components/analyser/TimeLoadChart';
import { ReadinessReport } from '@/components/analyser/ReadinessReport';

export function AnalyserPage() {
  const navigate = useNavigate();
  const { analysis, loading, error, analyse, analysePdf } = useAnalyser();
  
  const [paperText, setPaperText] = useState('');
  const [subject, setSubject] = useState('');
  const [totalMarks, setTotalMarks] = useState(100);
  const [duration, setDuration] = useState(180);
  const [paperFile, setPaperFile] = useState<File | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);

  const handleAnalyse = async () => {
    if (!paperText.trim() || !subject.trim()) return;
    
    await analyse({
      paper_text: paperText,
      subject,
      total_marks: totalMarks,
      duration_minutes: duration,
    });
  };

  const handleAnalyseUpload = async () => {
    if (!paperFile || !subject.trim()) return;
    await analysePdf(paperFile, {
      paper_text: '',
      subject,
      total_marks: totalMarks,
      duration_minutes: duration,
    });
  };

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty.toLowerCase()) {
      case 'easy': return 'bg-green';
      case 'medium': return 'bg-yellow';
      case 'hard': return 'bg-pink';
      default: return 'bg-orange';
    }
  };

  const wordCount = paperText.trim().split(/\s+/).filter(Boolean).length;

  return (
    <div className="min-h-screen bg-bg">
      <Navbar />

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Input Section */}
        {!analysis && (
          <div className="max-w-3xl mx-auto">
            {/* Header */}
            <div className="text-center mb-8 animate-fade-in-up">
              <h1 className="font-display text-5xl md:text-6xl mb-2">PAPER ANALYSIS</h1>
              <div className="mono-label text-ink/60">// AI-POWERED DIFFICULTY & BLOOM'S CLASSIFICATION</div>
            </div>

            <div className="card-brutal mb-6 animate-fade-in-up stagger-2">
              <h2 className="font-display text-2xl mb-4 flex items-center gap-3">
                <FileText className="w-6 h-6" />
                PASTE YOUR QUESTION PAPER
              </h2>
              
              <div
                className={`relative transition-all duration-200 ${isDragOver ? 'scale-[1.01]' : ''}`}
                onDragOver={(e) => { e.preventDefault(); setIsDragOver(true); }}
                onDragLeave={() => setIsDragOver(false)}
                onDrop={(e) => {
                  e.preventDefault();
                  setIsDragOver(false);
                  const text = e.dataTransfer.getData('text');
                  if (text) setPaperText(text);
                }}
              >
                <textarea
                  id="paper-text-input"
                  value={paperText}
                  onChange={(e) => setPaperText(e.target.value)}
                  placeholder={"Paste your question paper text here...\n\nExample format:\nQ.1 Define Newton's First Law. [3 marks]\nQ.2 Derive the equation of motion... [5 marks]\nQ.3 Calculate the work done when a force of 20N displaces an object by 5m at 30°. [4 marks]"}
                  className={`textarea-brutal h-64 mb-2 transition-all duration-200 ${isDragOver ? 'shadow-brutal-md border-cyan' : ''}`}
                />
                <div className="flex justify-between items-center mb-4">
                  <span className="mono-label text-ink/40 text-[10px]">
                    {wordCount > 0 ? `${wordCount} words` : 'Start typing or paste text...'}
                  </span>
                  {paperText.trim() && (
                    <button 
                      onClick={() => setPaperText('')}
                      className="mono-label text-pink text-[10px] hover:underline"
                    >
                      CLEAR
                    </button>
                  )}
                </div>
              </div>

              <div className="border-[2px] border-ink/20 p-4 mb-6 rounded-lg bg-white">
                <div className="font-display text-xl mb-3">OR UPLOAD PDF</div>
                <input
                  type="file"
                  accept="application/pdf,.pptx"
                  onChange={(e) => {
                    const file = e.target.files?.[0];
                    if (file) setPaperFile(file);
                  }}
                  className="input-brutal w-full"
                />
                {paperFile && (
                  <div className="mt-3 font-mono text-sm text-ink/70">
                    Selected file: {paperFile.name}
                  </div>
                )}
                <button
                  onClick={handleAnalyseUpload}
                  disabled={loading || !paperFile || !subject.trim()}
                  className="btn-cyan w-full mt-4 py-3 font-display text-base disabled:opacity-50"
                >
                  {loading ? 'ANALYSING PDF...' : 'ANALYSE PDF QUESTION PAPER'}
                </button>
              </div>

              <div className="grid grid-cols-3 gap-4 mb-6">
                <div>
                  <label className="mono-label text-ink/70 block mb-2">SUBJECT</label>
                  <input
                    id="analyse-subject-input"
                    type="text"
                    value={subject}
                    onChange={(e) => setSubject(e.target.value)}
                    placeholder="e.g., Physics"
                    className="input-brutal"
                  />
                </div>
                <div>
                  <label className="mono-label text-ink/70 block mb-2">TOTAL MARKS</label>
                  <input
                    type="number"
                    value={totalMarks}
                    onChange={(e) => setTotalMarks(Number(e.target.value))}
                    className="input-brutal"
                  />
                </div>
                <div>
                  <label className="mono-label text-ink/70 block mb-2">DURATION (MIN)</label>
                  <input
                    type="number"
                    value={duration}
                    onChange={(e) => setDuration(Number(e.target.value))}
                    className="input-brutal"
                  />
                </div>
              </div>

              <button
                id="analyse-button"
                onClick={handleAnalyse}
                disabled={loading || !paperText.trim() || !subject.trim()}
                className="btn-yellow w-full py-4 font-display text-xl disabled:opacity-50"
              >
                {loading ? (
                  <span className="flex items-center justify-center gap-3">
                    <div className="loader-square" />
                    ANALYSING PAPER...
                  </span>
                ) : (
                  'ANALYSE PAPER'
                )}
              </button>

              {error && (
                <div className="mt-4 bg-pink text-white p-4 border-[3px] border-ink font-mono text-sm animate-shake">
                  {error}
                </div>
              )}
            </div>

            {/* Instructions */}
            <div className="grid md:grid-cols-3 gap-4 animate-fade-in-up stagger-3">
              {[
                { icon: BookOpen, title: 'PASTE PAPER', desc: 'Copy and paste any question paper text' },
                { icon: BarChart3, title: 'GET ANALYSIS', desc: "AI analyses difficulty, Bloom's level, and time" },
                { icon: Clock, title: 'PLAN STRATEGY', desc: 'Use insights to optimize your preparation' },
              ].map((item) => (
                <div key={item.title} className="card-brutal text-center group hover:bg-bg transition-colors">
                  <item.icon className="w-8 h-8 mx-auto mb-3 text-ink group-hover:text-yellow transition-colors" />
                  <h3 className="font-display text-lg mb-2">{item.title}</h3>
                  <p className="body-md text-ink/70 text-sm">{item.desc}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Results Section */}
        {analysis && (
          <div className="space-y-8 animate-fade-in-up">
            {/* Overall Difficulty Banner */}
            <div className={`${getDifficultyColor(analysis.overall_difficulty)} border-[4px] border-ink p-8 text-center`}>
              <div className="mono-label text-ink/70 mb-2">// OVERALL DIFFICULTY</div>
              <h2 className="font-display text-5xl md:text-6xl text-ink">
                THIS PAPER IS {analysis.overall_difficulty.toUpperCase()} DIFFICULTY
              </h2>
            </div>

            {/* Mismatch Warning */}
            {analysis.time_vs_marks_mismatch && (
              <div className="bg-pink text-white border-[4px] border-ink p-6 flex items-start gap-4 animate-shake">
                <AlertTriangle className="w-8 h-8 flex-shrink-0" />
                <div>
                  <h3 className="font-display text-2xl mb-2">TIME-MARKS MISMATCH DETECTED</h3>
                  <p className="body-md">
                    Some questions may require more time than their mark value suggests. 
                    Plan your time allocation carefully.
                  </p>
                </div>
              </div>
            )}

            {/* Question Insights Table */}
            <DifficultyGrid insights={analysis.question_insights} />

            {/* Charts */}
            <div className="grid lg:grid-cols-2 gap-8">
              <TimeLoadChart insights={analysis.question_insights} />
              <div className="card-brutal">
                <h3 className="font-display text-2xl mb-4">BLOOM'S DISTRIBUTION</h3>
                <div className="space-y-3">
                  {Object.entries(analysis.bloom_distribution).map(([level, count]) => (
                    <div key={level} className="flex items-center gap-4">
                      <span className="mono-label w-24">{level}</span>
                      <div className="flex-1 h-6 border-[2px] border-ink bg-white overflow-hidden">
                        <div
                          className="h-full bg-yellow transition-all duration-700"
                          style={{
                            width: `${(count / Math.max(...Object.values(analysis.bloom_distribution), 1)) * 100}%`,
                          }}
                        />
                      </div>
                      <span className="mono-label w-8 text-right">{count}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Length Distribution */}
            <div className="card-brutal">
              <h3 className="font-display text-2xl mb-4">LENGTH DISTRIBUTION</h3>
              <div className="flex gap-4">
                {Object.entries(analysis.length_distribution).map(([length, count]) => (
                  <div key={length} className="flex-1 text-center">
                    <div
                      className={`border-[3px] border-ink flex items-end justify-center pb-2 transition-all duration-500 ${
                        length === 'Short' ? 'bg-green' : length === 'Medium' ? 'bg-yellow' : 'bg-pink'
                      }`}
                      style={{
                        height: `${Math.max(60, (count / Math.max(...Object.values(analysis.length_distribution), 1)) * 120)}px`,
                      }}
                    >
                      <span className="font-display text-2xl">{count}</span>
                    </div>
                    <span className="mono-label mt-2 block">{length}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Readiness Report */}
            <ReadinessReport 
              report={analysis.student_readiness_report} 
              recommendations={analysis.recommendations}
            />

            {/* Actions */}
            <div className="flex gap-4">
              <button
                id="go-to-evaluate"
                onClick={() => navigate('/evaluate')}
                className="btn-cyan flex-1 py-4 font-display text-xl flex items-center justify-center gap-2"
              >
                EVALUATE ANSWERS
                <ArrowRight className="w-5 h-5" />
              </button>
              <button
                onClick={() => window.location.reload()}
                className="btn-ghost py-4 px-8"
              >
                ANALYSE ANOTHER
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
