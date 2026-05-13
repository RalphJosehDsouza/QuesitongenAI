import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Cell } from 'recharts';

interface BloomsChartProps {
  data: Record<string, number>;
  compact?: boolean;
}

export function BloomsChart({ data, compact = false }: BloomsChartProps) {
  const chartData = Object.entries(data).map(([name, value]) => ({
    name: name.slice(0, 3).toUpperCase(),
    fullName: name,
    value,
  }));

  const total = chartData.reduce((sum, d) => sum + d.value, 0);

  if (compact) {
    return (
      <div className="flex items-end justify-center gap-1 h-12">
        {chartData.map((d) => (
          <div
            key={d.fullName}
            className="w-3 bg-ink"
            style={{
              height: total > 0 ? `${(d.value / Math.max(...chartData.map(x => x.value))) * 100}%` : '20%',
              opacity: d.value > 0 ? 1 : 0.3,
            }}
            title={`${d.fullName}: ${d.value}`}
          />
        ))}
      </div>
    );
  }

  return (
    <div className="h-64">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
          <XAxis
            dataKey="name"
            axisLine={{ stroke: '#0D0D0D', strokeWidth: 2 }}
            tickLine={{ stroke: '#0D0D0D', strokeWidth: 2 }}
            tick={{ fontFamily: 'Space Mono', fontSize: 12 }}
          />
          <YAxis
            axisLine={{ stroke: '#0D0D0D', strokeWidth: 2 }}
            tickLine={{ stroke: '#0D0D0D', strokeWidth: 2 }}
            tick={{ fontFamily: 'Space Mono', fontSize: 12 }}
            allowDecimals={false}
          />
          <Bar dataKey="value" stroke="#0D0D0D" strokeWidth={2}>
            {chartData.map((entry, index) => (
              <Cell
                key={`cell-${index}`}
                fill={entry.value > 0 ? '#FFE600' : '#F5F0E8'}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
