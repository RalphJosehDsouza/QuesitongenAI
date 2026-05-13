interface ReadinessReportProps {
  report: string;
  recommendations: string[];
}

export function ReadinessReport({ report, recommendations }: ReadinessReportProps) {
  return (
    <div className="bg-ink text-bg p-8 border-[4px] border-ink">
      <div className="mono-label text-yellow mb-4">// AI READINESS REPORT</div>
      
      <div className="body-md mb-8 whitespace-pre-line">
        {report}
      </div>

      <div>
        <h4 className="font-display text-xl mb-4">RECOMMENDATIONS</h4>
        <div className="space-y-3">
          {recommendations.map((rec, index) => (
            <div key={index} className="flex items-start gap-4">
              <span className="bg-yellow text-ink font-display text-lg px-2 py-0.5">
                {String(index + 1).padStart(2, '0')}
              </span>
              <span className="body-md pt-1">{rec}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
