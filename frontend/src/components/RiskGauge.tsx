import { motion } from "framer-motion";
import { riskColor, riskHex } from "../utils/risk";

interface Props {
  score: number;
  level: string;
  meaning: string;
  size?: "sm" | "lg";
}

export default function RiskGauge({ score, level, meaning, size = "lg" }: Props) {
  const r = size === "lg" ? 80 : 48;
  const stroke = size === "lg" ? 10 : 6;
  const circ = Math.PI * r;
  const progress = (score / 100) * circ;
  const color = riskHex(level);

  return (
    <div className="flex flex-col items-center gap-3">
      <svg
        width={(r + stroke) * 2}
        height={r + stroke + 12}
        viewBox={`0 0 ${(r + stroke) * 2} ${r + stroke + 12}`}
      >
        <defs>
          <linearGradient id={`rg-${level}`} x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor={color} stopOpacity="0.4" />
            <stop offset="100%" stopColor={color} />
          </linearGradient>
        </defs>
        {/* Track */}
        <path
          d={arc(r + stroke, r + stroke, r)}
          fill="none"
          className="stroke-surface-200"
          strokeWidth={stroke}
          strokeLinecap="round"
        />
        {/* Progress */}
        <motion.path
          d={arc(r + stroke, r + stroke, r)}
          fill="none"
          stroke={`url(#rg-${level})`}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circ}
          initial={{ strokeDashoffset: circ }}
          animate={{ strokeDashoffset: circ - progress }}
          transition={{ duration: 1.2, ease: "easeOut" }}
        />
        {/* Score */}
        <text
          x={r + stroke}
          y={r - (size === "lg" ? 4 : 0)}
          textAnchor="middle"
          className="fill-surface-800 font-bold"
          fontSize={size === "lg" ? 36 : 20}
        >
          {score}
        </text>
        <text
          x={r + stroke}
          y={r + (size === "lg" ? 22 : 14)}
          textAnchor="middle"
          className="fill-surface-400"
          fontSize={size === "lg" ? 12 : 9}
        >
          / 100
        </text>
      </svg>
      <div className="flex flex-col items-center gap-1">
        <span className={`font-bold text-sm tracking-wider uppercase ${riskColor(level)}`}>{level}</span>
        {size === "lg" && <span className="text-xs text-surface-400 text-center max-w-[200px]">{meaning}</span>}
      </div>
    </div>
  );
}

function arc(cx: number, cy: number, r: number): string {
  return `M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy}`;
}
