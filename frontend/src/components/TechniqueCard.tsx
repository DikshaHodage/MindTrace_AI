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
      className="card p-5"
    >
      <button onClick={() => setExpanded(!expanded)} className="w-full text-left flex items-start gap-3">
        <div className="mt-0.5 w-9 h-9 rounded-xl bg-orange-50 dark:bg-orange-500/10 flex items-center justify-center shrink-0">
          <AlertTriangle size={16} className="text-risk-elevated" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <h4 className="font-semibold text-surface-800 text-sm">{technique.name}</h4>
            <span className="text-[10px] text-surface-400 font-mono bg-surface-100 dark:bg-surface-200 px-2 py-0.5 rounded-full">{technique.category}</span>
          </div>
          <div className="mt-2 flex items-center gap-3">
            <div className="flex-1 h-2 bg-surface-200 rounded-full overflow-hidden max-w-[140px]">
              <motion.div
                className="h-full bg-gradient-to-r from-brand to-brand-light rounded-full"
                initial={{ width: 0 }}
                animate={{ width: `${pct}%` }}
                transition={{ duration: 0.8, delay: index * 0.06 + 0.3 }}
              />
            </div>
            <span className="text-xs font-mono text-brand font-semibold">{pct}%</span>
            <span className="text-[10px] text-surface-400 font-mono">{technique.source}</span>
          </div>
        </div>
        <div className="text-surface-400 hover:text-surface-600 transition-colors">
          {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </div>
      </button>

      {expanded && (
        <motion.div
          initial={{ height: 0, opacity: 0 }}
          animate={{ height: "auto", opacity: 1 }}
          className="mt-4 pt-4 border-t border-surface-200 space-y-3"
        >
          <p className="text-sm text-surface-600 leading-relaxed">{technique.explanation}</p>
          {technique.evidence.length > 0 && (
            <div className="space-y-1.5">
              <p className="text-[11px] text-surface-400 uppercase tracking-wider font-semibold">Evidence</p>
              {technique.evidence.map((e, i) => (
                <div key={i} className="text-xs bg-surface-100 dark:bg-surface-200 rounded-xl px-3 py-2">
                  <span className="text-brand font-mono">"{e.text}"</span>
                  <span className="text-surface-500 ml-2">— {e.explanation}</span>
                </div>
              ))}
            </div>
          )}
        </motion.div>
      )}
    </motion.div>
  );
}
