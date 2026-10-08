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
import { useTheme } from "../hooks/useTheme";

interface Props {
  emotion: EmotionResult;
}

export default function EmotionChart({ emotion }: Props) {
  const { theme } = useTheme();
  const isDark = theme === "dark";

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
      <div className="card p-8 text-center text-surface-400 text-sm">
        No significant emotional signals detected.
      </div>
    );
  }

  return (
    <div className="card p-6">
      <div className="flex items-center justify-between mb-4 flex-wrap gap-2">
        <h3 className="section-title">Emotion Analysis</h3>
        <div className="flex items-center gap-4 text-xs text-surface-400">
          <span>Dominant: <span className="text-brand font-medium">{emotion.dominant.join(", ") || "—"}</span></span>
          <span>Target: <span className="text-mint font-medium">{emotion.target_emotion_label}</span></span>
        </div>
      </div>

      <ResponsiveContainer width="100%" height={280}>
        <RadarChart data={data} cx="50%" cy="50%" outerRadius="70%">
          <PolarGrid stroke={isDark ? "#243049" : "#e2e8f0"} />
          <PolarAngleAxis dataKey="name" tick={{ fill: isDark ? "#94a3b8" : "#64748b", fontSize: 11 }} />
          <PolarRadiusAxis domain={[0, 100]} tick={false} axisLine={false} />
          <Radar
            name="Score"
            dataKey="score"
            stroke="#6366f1"
            fill="#6366f1"
            fillOpacity={0.15}
            strokeWidth={2}
          />
          <Tooltip
            contentStyle={{
              background: isDark ? "#1a2236" : "#ffffff",
              border: `1px solid ${isDark ? "#243049" : "#e2e8f0"}`,
              borderRadius: 12,
              fontSize: 12,
              boxShadow: "0 4px 16px rgba(0,0,0,0.12)",
            }}
            labelStyle={{ color: isDark ? "#f1f5f9" : "#0f172a", fontWeight: 600 }}
          />
        </RadarChart>
      </ResponsiveContainer>

      <div className="mt-3 flex items-center gap-4 justify-center">
        <span className="text-xs text-surface-400">
          Intensity: <span className="text-surface-800 font-mono font-semibold">{Math.round(emotion.intensity * 100)}%</span>
        </span>
        <span className="text-[10px] text-surface-400 font-mono bg-surface-100 dark:bg-surface-200 px-2 py-0.5 rounded-full">{emotion.source}</span>
      </div>
    </div>
  );
}
