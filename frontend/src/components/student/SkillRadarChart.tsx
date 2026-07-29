import { RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, ResponsiveContainer } from 'recharts';
import type { AbilityDimension } from '@/types/models';
import { ABILITY_DIMENSIONS } from '@/constants';

interface SkillRadarChartProps {
  dimensions: AbilityDimension[];
}

export function SkillRadarChart({ dimensions }: SkillRadarChartProps) {
  const safeDimensions = Array.isArray(dimensions) ? dimensions : [];
  const data = ABILITY_DIMENSIONS.map((dim) => {
    const found = safeDimensions.find((d) => d.dimension === dim.key);
    return {
      dimension: dim.label,
      score: found ? found.score : 0,
      fullMark: 100,
    };
  });

  return (
    <div className="w-full h-80">
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart data={data} cx="50%" cy="50%" outerRadius="75%">
          <PolarGrid stroke="#C5C9D8" strokeWidth={1} />
          <PolarAngleAxis
            dataKey="dimension"
            tick={{ fill: '#3D4B7A', fontSize: 12, fontFamily: 'IBM Plex Sans' }}
          />
          <PolarRadiusAxis
            angle={30}
            domain={[0, 100]}
            tick={{ fill: '#9EA5BD', fontSize: 10 }}
            axisLine={false}
          />
          <Radar
            name="能力值"
            dataKey="score"
            stroke="#D4A853"
            fill="#D4A853"
            fillOpacity={0.2}
            strokeWidth={2}
          />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
