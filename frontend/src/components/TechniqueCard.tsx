import { motion } from "framer-motion";
import { AlertTriangle, ChevronDown, ChevronUp } from "lucide-react";
import { useState } from "react";
import type { TechniqueDetection } from "../types/analysis";

interface Props {
  technique: TechniqueDetection;
  index: number;
}

export default function TechniqueCard({ technique, index }: Props) {
  const [expanded, setExpanded] = useState(false);
  const pct = Math.round(technique.confidence * 100);

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.06 }}
      className="glass-card p-4"
    >
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full text-left flex items-start gap-3"
      >
        <div className="mt-0.5 p-1.5 rounded-lg bg-risk-elevated/10">
          <AlertTriangle size={16} className="text-risk-elevated" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <h4 className="font-semibold text-white text-sm">{technique.name}</h4>
            <span className="text-[11px] text-gray-500 font-mono">{technique.category}</span>
          </div>
          <div className="mt-1 flex items-center gap-3">
            <div className="flex-1 h-1.5 bg-ink-700 rounded-full overflow-hidden max-w-[120px]">
              <motion.div
                className="h-full bg-accent rounded-full"
                initial={{ width: 0 }}
                animate={{ width: `${pct}%` }}
                transition={{ duration: 0.8, delay: index * 0.06 + 0.3 }}
              />
            </div>
            <span className="text-xs font-mono text-accent">{pct}%</span>
            <span className="text-[10px] text-gray-600">{technique.source}</span>
          </div>
        </div>
        <div className="text-gray-500">
          {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </div>
      </button>

      {expanded && (
        <motion.div
          initial={{ height: 0, opacity: 0 }}
          animate={{ height: "auto", opacity: 1 }}
          className="mt-3 pt-3 border-t border-ink-700 space-y-2"
        >
          <p className="text-sm text-gray-300">{technique.explanation}</p>
          {technique.evidence.length > 0 && (
            <div className="space-y-1">
              <p className="text-[11px] text-gray-500 uppercase tracking-wider font-semibold">
                Evidence
              </p>
              {technique.evidence.map((e, i) => (
                <div key={i} className="text-xs bg-ink-800 rounded px-2 py-1.5">
                  <span className="text-accent font-mono">"{e.text}"</span>
                  <span className="text-gray-400 ml-2">— {e.explanation}</span>
                </div>
              ))}
            </div>
          )}
        </motion.div>
      )}
    </motion.div>
  );
}
