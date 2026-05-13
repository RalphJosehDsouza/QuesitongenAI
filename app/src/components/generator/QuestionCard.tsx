import { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import type { Question } from '@/types';

interface QuestionCardProps {
  question: Question;
}

export function QuestionCard({ question }: QuestionCardProps) {
  const [expanded, setExpanded] = useState(false);

  const { difficulty } = question;

  return (
    <div className="card-brutal">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <span className="font-display text-xl">Q.{question.question_number}</span>
        <span className="badge-bloom">{question.marks} MARKS</span>
      </div>

      {/* Question Text */}
      <p className="body-md mb-4">{question.question_text}</p>

      {/* Difficulty Badges */}
      <div className="flex flex-wrap gap-2 mb-4">
        <span className={`badge-${difficulty.conceptual.toLowerCase()}`}>
          {difficulty.conceptual}
        </span>
        <span className="badge-bloom">{difficulty.bloom_level}</span>
        <span className="badge-length">{difficulty.length_category}</span>
        <span className="badge-time">~{difficulty.estimated_time_minutes} MIN</span>
      </div>

      {/* Expandable Section */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex items-center gap-2 text-ink/70 hover:text-ink transition-colors"
      >
        {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        <span className="mono-label">KEY CONCEPTS & MODEL ANSWER</span>
      </button>

      {expanded && (
        <div className="mt-4 pt-4 border-t-[2px] border-ink/20">
          <div className="mb-4">
            <span className="mono-label text-ink/60 block mb-2">KEY CONCEPTS:</span>
            <div className="flex flex-wrap gap-2">
              {question.key_concepts.map((concept) => (
                <span key={concept} className="badge-bloom">
                  {concept}
                </span>
              ))}
            </div>
          </div>
          <div>
            <span className="mono-label text-ink/60 block mb-2">MODEL ANSWER:</span>
            <p className="body-md bg-bg p-4 border-[2px] border-ink/20">{question.model_answer}</p>
          </div>
        </div>
      )}
    </div>
  );
}
