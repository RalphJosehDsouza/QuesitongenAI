import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Tooltip, Cell } from 'recharts';
import type { QuestionInsight } from '@/types';

interface TimeLoadChartProps {
  insights: QuestionInsight[];
}

export function TimeLoadChart({ insights }: TimeLoadChartProps) {
  const data = insights.map((i) => ({
    q: `Q${i.question_number}`,
    time: i.estimated_time_minutes,
    marks: i.marks,
    difficulty: i.conceptual_difficulty,
  }));

  return (
    <div className="card-brutal">
      <h3 className="font-display text-2xl mb-4">TIME LOAD PER QUESTION</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
            <XAxis
              dataKey="q"
              axisLine={{ stroke: '#0D0D0D', strokeWidth: 2 }}
              tickLine={{ stroke: '#0D0D0D', strokeWidth: 2 }}
              tick={{ fontFamily: 'Space Mono', fontSize: 11 }}
            />
            <YAxis
              axisLine={{ stroke: '#0D0D0D', strokeWidth: 2 }}
              tickLine={{ stroke: '#0D0D0D', strokeWidth: 2 }}
              tick={{ fontFamily: 'Space Mono', fontSize: 11 }}
              label={{ value: 'Minutes', angle: -90, position: 'insideLeft', style: { fontFamily: 'Space Mono', fontSize: 10 } }}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: '#FFFFFF',
                border: '3px solid #0D0D0D',
                fontFamily: 'Space Mono',
                fontSize: 12,
              }}
            />
            <Bar dataKey="time" stroke="#0D0D0D" strokeWidth={2}>
              {data.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={entry.difficulty === 'Easy' ? '#00FF94' : entry.difficulty === 'Medium' ? '#FFE600' : '#FF3B5C'}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      <div className="flex justify-center gap-4 mt-4">
        <span className="flex items-center gap-2 text-xs font-mono">
          <span className="w-3 h-3 bg-green border-[2px] border-ink" /> Easy
        </span>
        <span className="flex items-center gap-2 text-xs font-mono">
          <span className="w-3 h-3 bg-yellow border-[2px] border-ink" /> Medium
        </span>
        <span className="flex items-center gap-2 text-xs font-mono">
          <span className="w-3 h-3 bg-pink border-[2px] border-ink" /> Hard
        </span>
      </div>
    </div>
  );
}
