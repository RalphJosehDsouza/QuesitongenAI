import { useNavigate } from 'react-router-dom';
import { BookOpen, GraduationCap, ArrowRight, BarChart3, Brain, Shield, Zap } from 'lucide-react';
import { useStore } from '@/store/useStore';

export function LandingPage() {
  const navigate = useNavigate();
  const { setUserMode } = useStore();

  const handleTeacherMode = () => {
    setUserMode('teacher');
    navigate('/generate');
  };

  const handleStudentMode = () => {
    setUserMode('student');
    navigate('/analyse');
  };

  return (
    <div className="min-h-screen bg-ink flex flex-col relative overflow-hidden">
      {/* Animated Background Grid */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute inset-0 bg-grid-pattern opacity-[0.04]" />
        <div className="absolute top-20 -left-32 w-96 h-96 bg-yellow/5 rounded-full blur-3xl animate-float" />
        <div className="absolute bottom-20 -right-32 w-96 h-96 bg-cyan/5 rounded-full blur-3xl animate-float-delayed" />
      </div>

      {/* Top Bar */}
      <header className="px-6 py-4 border-b-[3px] border-bg/20 relative z-10">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="font-display text-2xl text-bg tracking-wide">
              QUESTIONFORGE<span className="text-yellow">AI</span>
            </span>
            <span className="mono-label text-bg/60 ml-4 hidden sm:inline">
              // INTELLIGENT ASSESSMENT SYSTEM
            </span>
          </div>
          <div className="flex items-center gap-3">
            <span className="badge-bloom text-[10px]">v1.0</span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 flex flex-col items-center justify-center px-6 py-12 relative z-10">
        {/* Hero Text */}
        <div className="text-center mb-16">
          <h1 className="display-xl text-bg mb-2">
            <span className="animate-fade-in-up stagger-1 inline-block">GENERATE.</span>
          </h1>
          <h1 className="display-xl text-bg mb-2">
            <span className="animate-fade-in-up stagger-2 inline-block">ANALYSE.</span>
          </h1>
          <h1 className="display-xl text-yellow">
            <span className="animate-fade-in-up stagger-3 inline-block">EVALUATE.</span>
          </h1>
          <p className="body-md text-bg/50 mt-6 max-w-xl mx-auto animate-fade-in-up stagger-4">
            AI-powered question paper generation with Bloom's Taxonomy classification,
            difficulty analysis, and intelligent answer evaluation.
          </p>
        </div>

        {/* Mode Cards */}
        <div className="grid md:grid-cols-2 gap-8 w-full max-w-5xl animate-fade-in-up stagger-4">
          {/* Teacher Mode Card */}
          <button
            id="teacher-mode-card"
            onClick={handleTeacherMode}
            className="group text-left bg-yellow border-[4px] border-ink shadow-brutal-lg p-8 transition-all duration-150 hover:translate-x-[-4px] hover:translate-y-[-4px] hover:shadow-brutal-xl relative overflow-hidden"
          >
            {/* Decorative corner */}
            <div className="absolute top-0 right-0 w-16 h-16 bg-ink/10 transform rotate-45 translate-x-8 -translate-y-8" />
            
            <div className="flex items-start justify-between mb-6">
              <BookOpen className="w-12 h-12 text-ink" strokeWidth={2.5} />
              <ArrowRight className="w-8 h-8 text-ink opacity-0 group-hover:opacity-100 transition-all duration-200 transform group-hover:translate-x-1" />
            </div>
            <h2 className="font-display text-4xl text-ink mb-3">TEACHER MODE</h2>
            <p className="body-md text-ink/80 mb-6">
              Generate balanced question papers with AI-powered difficulty classification
            </p>
            <div className="flex flex-wrap gap-2 mb-6">
              <span className="text-[10px] font-mono bg-ink/10 text-ink px-2 py-1 border border-ink/20">GENERATE</span>
              <span className="text-[10px] font-mono bg-ink/10 text-ink px-2 py-1 border border-ink/20">CLASSIFY</span>
              <span className="text-[10px] font-mono bg-ink/10 text-ink px-2 py-1 border border-ink/20">EXPORT</span>
            </div>
            <div className="btn-dark inline-flex items-center gap-2">
              START GENERATING
              <ArrowRight className="w-4 h-4" />
            </div>
          </button>

          {/* Student Mode Card */}
          <button
            id="student-mode-card"
            onClick={handleStudentMode}
            className="group text-left bg-cyan border-[4px] border-ink shadow-brutal-lg p-8 transition-all duration-150 hover:translate-x-[-4px] hover:translate-y-[-4px] hover:shadow-brutal-xl relative overflow-hidden"
          >
            {/* Decorative corner */}
            <div className="absolute top-0 right-0 w-16 h-16 bg-ink/10 transform rotate-45 translate-x-8 -translate-y-8" />

            <div className="flex items-start justify-between mb-6">
              <GraduationCap className="w-12 h-12 text-ink" strokeWidth={2.5} />
              <ArrowRight className="w-8 h-8 text-ink opacity-0 group-hover:opacity-100 transition-all duration-200 transform group-hover:translate-x-1" />
            </div>
            <h2 className="font-display text-4xl text-ink mb-3">STUDENT MODE</h2>
            <p className="body-md text-ink/80 mb-6">
              Analyse papers, evaluate answers, and track your performance
            </p>
            <div className="flex flex-wrap gap-2 mb-6">
              <span className="text-[10px] font-mono bg-ink/10 text-ink px-2 py-1 border border-ink/20">ANALYSE</span>
              <span className="text-[10px] font-mono bg-ink/10 text-ink px-2 py-1 border border-ink/20">EVALUATE</span>
              <span className="text-[10px] font-mono bg-ink/10 text-ink px-2 py-1 border border-ink/20">IMPROVE</span>
            </div>
            <div className="btn-dark inline-flex items-center gap-2">
              START ANALYSING
              <ArrowRight className="w-4 h-4" />
            </div>
          </button>
        </div>

        {/* Feature Highlights */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-16 w-full max-w-5xl">
          {[
            { icon: Brain, label: "BLOOM'S TAXONOMY", desc: "6-level classification" },
            { icon: BarChart3, label: "4-AXIS MODEL", desc: "Multi-dimensional analysis" },
            { icon: Shield, label: "LENGTH-AWARE", desc: "Smart grading system" },
            { icon: Zap, label: "AI-POWERED", desc: "Gemini / Local ML" },
          ].map((feat, i) => (
            <div
              key={feat.label}
              className={`border-[2px] border-bg/20 p-4 text-center transition-all duration-300 hover:border-yellow/50 hover:bg-bg/5 animate-fade-in-up`}
              style={{ animationDelay: `${400 + i * 100}ms` }}
            >
              <feat.icon className="w-6 h-6 text-yellow mx-auto mb-2" />
              <div className="mono-label text-bg text-[10px] mb-1">{feat.label}</div>
              <div className="text-bg/40 text-[11px] font-mono">{feat.desc}</div>
            </div>
          ))}
        </div>

        {/* Stats Strip */}
        <div className="flex flex-wrap justify-center gap-8 mt-12">
          {[
            { value: '184+', label: 'Questions in DB' },
            { value: '118', label: 'Papers Trained' },
            { value: '6', label: 'Bloom Levels' },
            { value: '3', label: 'AI Providers' },
          ].map((stat) => (
            <div key={stat.label} className="text-center">
              <div className="font-display text-3xl text-yellow">{stat.value}</div>
              <div className="mono-label text-bg/40 text-[10px]">{stat.label}</div>
            </div>
          ))}
        </div>
      </main>

      {/* Footer */}
      <footer className="px-6 py-4 border-t-[3px] border-bg/20 relative z-10">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="mono-label text-bg/40">
            // POWERED BY GEMINI AI + LOCAL ML MODELS
          </div>
          <div className="mono-label text-bg/40 hidden sm:block">
            // NEO-BRUTALIST DESIGN
          </div>
        </div>
      </footer>
    </div>
  );
}
