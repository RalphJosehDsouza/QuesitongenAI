import { AlertTriangle } from 'lucide-react';
import type { QuestionInsight } from '@/types';

interface DifficultyGridProps {
  insights: QuestionInsight[];
}

export function DifficultyGrid({ insights }: DifficultyGridProps) {
  const getBadgeClass = (difficulty: string) => {
    switch (difficulty.toLowerCase()) {
      case 'easy': return 'badge-easy';
      case 'medium': return 'badge-medium';
      case 'hard': return 'badge-hard';
      default: return 'badge-bloom';
    }
  };

  return (
    <div className="card-brutal overflow-x-auto">
      <h3 className="font-display text-2xl mb-4">QUESTION INSIGHTS</h3>
      <table className="w-full">
        <thead>
          <tr className="border-b-[3px] border-ink">
            <th className="text-left p-3 mono-label">Q#</th>
            <th className="text-left p-3 mono-label min-w-[200px]">QUESTION</th>
            <th className="text-left p-3 mono-label">CONCEPTUAL</th>
            <th className="text-left p-3 mono-label">BLOOM'S</th>
            <th className="text-left p-3 mono-label">LENGTH</th>
            <th className="text-left p-3 mono-label">MARKS</th>
            <th className="text-left p-3 mono-label">TIME</th>
            <th className="text-left p-3 mono-label">WARNING</th>
          </tr>
        </thead>
        <tbody>
          {insights.map((insight, index) => (
            <tr 
              key={`q-${index}-${insight.question_number}`} 
              className={`border-b-[2px] border-ink/20 ${index % 2 === 1 ? 'bg-bg' : 'bg-white'}`}
            >
              <td className="p-3 font-display text-lg">{insight.question_number}</td>
              <td className="p-3 font-mono text-xs text-ink/70 max-w-[280px] truncate" title={insight.detected_text}>
                {insight.detected_text || '—'}
              </td>
              <td className="p-3">
                <span className={getBadgeClass(insight.conceptual_difficulty)}>
                  {insight.conceptual_difficulty}
                </span>
              </td>
              <td className="p-3">
                <span className="badge-bloom">{insight.bloom_level}</span>
              </td>
              <td className="p-3">
                <span className="badge-length">{insight.length_category}</span>
              </td>
              <td className="p-3 font-mono">{insight.marks}</td>
              <td className="p-3 font-mono">{insight.estimated_time_minutes}m</td>
              <td className="p-3">
                {insight.mismatch_warnings.length > 0 ? (
                  <div className="flex items-center gap-2 text-pink">
                    <AlertTriangle className="w-4 h-4" />
                    <span className="text-xs font-mono">{insight.mismatch_warnings[0]}</span>
                  </div>
                ) : (
                  <span className="text-ink/40">—</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
