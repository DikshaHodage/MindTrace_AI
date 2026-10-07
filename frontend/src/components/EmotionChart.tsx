import {
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import type { EmotionResult } from "../types/analysis";

interface Props {
  emotion: EmotionResult;
}

export default function EmotionChart({ emotion }: Props) {
  const data = emotion.scores
    .filter((s) => s.score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, 8)
    .map((s) => ({
      name: s.emotion.charAt(0).toUpperCase() + s.emotion.slice(1),
      score: Math.round(s.score * 100),
      expressed: Math.round(s.expressed * 100),
      targeted: Math.round(s.targeted * 100),
    }));

  if (data.length === 0) {
    return (
      <div className="glass-card p-6 text-center text-gray-500 text-sm">
        No significant emotional signals detected.
      </div>
    );
  }

  return (
    <div className="glass-card p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-semibold text-white text-sm">Emotion Analysis</h3>
        <div className="flex items-center gap-3 text-[11px] text-gray-500">
          <span>Dominant: {emotion.dominant.join(", ") || "—"}</span>
          <span>Target: {emotion.target_emotion_label}</span>
        </div>
      </div>

      <ResponsiveContainer width="100%" height={260}>
        <RadarChart data={data} cx="50%" cy="50%" outerRadius="70%">
          <PolarGrid stroke="#1c2540" />
          <PolarAngleAxis dataKey="name" tick={{ fill: "#9ca3af", fontSize: 11 }} />
          <PolarRadiusAxis domain={[0, 100]} tick={false} axisLine={false} />
          <Radar
            name="Score"
            dataKey="score"
            stroke="#6ee7f9"
            fill="#6ee7f9"
            fillOpacity={0.15}
            strokeWidth={2}
          />
          <Tooltip
            contentStyle={{
              background: "#0e1322",
              border: "1px solid #1c2540",
              borderRadius: 8,
              fontSize: 12,
            }}
            labelStyle={{ color: "#fff", fontWeight: 600 }}
          />
        </RadarChart>
      </ResponsiveContainer>

      <div className="mt-2 flex items-center gap-4 justify-center">
        <span className="text-xs text-gray-500">
          Intensity: <span className="text-white font-mono">{Math.round(emotion.intensity * 100)}%</span>
        </span>
        <span className="text-[10px] text-gray-600 font-mono">{emotion.source}</span>
      </div>
    </div>
  );
}
