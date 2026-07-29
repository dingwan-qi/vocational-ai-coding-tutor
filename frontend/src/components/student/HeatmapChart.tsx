interface HeatmapData {
  date: string;
  count: number;
}

interface HeatmapChartProps {
  data: HeatmapData[];
  title?: string;
}

export function HeatmapChart({ data, title = '学习活跃度' }: HeatmapChartProps) {
  const maxCount = Math.max(...data.map((d) => d.count), 1);

  function getColor(count: number): string {
    const ratio = count / maxCount;
    if (ratio === 0) return 'bg-cream-200';
    if (ratio <= 0.25) return 'bg-gold-100';
    if (ratio <= 0.5) return 'bg-gold-300';
    if (ratio <= 0.75) return 'bg-gold-500';
    return 'bg-gold-700';
  }

  return (
    <div>
      {title && <h3 className="text-sm font-medium text-navy-600 mb-3">{title}</h3>}
      <div className="grid grid-cols-7 gap-1">
        {data.map((item) => (
          <div
            key={item.date}
            className={`aspect-square rounded-sm ${getColor(item.count)}`}
            title={`${item.date}: ${item.count} 次提交`}
          />
        ))}
      </div>
      <div className="flex items-center justify-end gap-1.5 mt-2 text-xs text-navy-400">
        <span>少</span>
        <div className="w-3 h-3 rounded-sm bg-cream-200" />
        <div className="w-3 h-3 rounded-sm bg-gold-100" />
        <div className="w-3 h-3 rounded-sm bg-gold-300" />
        <div className="w-3 h-3 rounded-sm bg-gold-500" />
        <div className="w-3 h-3 rounded-sm bg-gold-700" />
        <span>多</span>
      </div>
    </div>
  );
}
