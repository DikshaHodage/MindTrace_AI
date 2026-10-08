import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Highlighter } from "lucide-react";
import type { Highlight } from "../types/analysis";

interface Props {
  text: string;
  highlights: Highlight[];
}

const TECHNIQUE_COLORS: Record<string, string> = {
  fomo: "bg-amber-100 dark:bg-amber-500/15 border-amber-300 dark:border-amber-500/30 text-amber-800 dark:text-amber-200",
  urgency: "bg-red-100 dark:bg-red-500/15 border-red-300 dark:border-red-500/30 text-red-800 dark:text-red-200",
  scarcity: "bg-orange-100 dark:bg-orange-500/15 border-orange-300 dark:border-orange-500/30 text-orange-800 dark:text-orange-200",
  fear_appeal: "bg-rose-100 dark:bg-rose-500/15 border-rose-300 dark:border-rose-500/30 text-rose-800 dark:text-rose-200",
  guilt: "bg-purple-100 dark:bg-purple-500/15 border-purple-300 dark:border-purple-500/30 text-purple-800 dark:text-purple-200",
  flattery: "bg-pink-100 dark:bg-pink-500/15 border-pink-300 dark:border-pink-500/30 text-pink-800 dark:text-pink-200",
  social_proof: "bg-blue-100 dark:bg-blue-500/15 border-blue-300 dark:border-blue-500/30 text-blue-800 dark:text-blue-200",
  authority: "bg-indigo-100 dark:bg-indigo-500/15 border-indigo-300 dark:border-indigo-500/30 text-indigo-800 dark:text-indigo-200",
  status: "bg-yellow-100 dark:bg-yellow-500/15 border-yellow-300 dark:border-yellow-500/30 text-yellow-800 dark:text-yellow-200",
  threat: "bg-red-100 dark:bg-red-600/15 border-red-400 dark:border-red-600/30 text-red-900 dark:text-red-300",
  emotional_pressure: "bg-fuchsia-100 dark:bg-fuchsia-500/15 border-fuchsia-300 dark:border-fuchsia-500/30 text-fuchsia-800 dark:text-fuchsia-200",
  repetition: "bg-teal-100 dark:bg-teal-500/15 border-teal-300 dark:border-teal-500/30 text-teal-800 dark:text-teal-200",
  excessive_certainty: "bg-cyan-100 dark:bg-cyan-500/15 border-cyan-300 dark:border-cyan-500/30 text-cyan-800 dark:text-cyan-200",
  reward_appeal: "bg-emerald-100 dark:bg-emerald-500/15 border-emerald-300 dark:border-emerald-500/30 text-emerald-800 dark:text-emerald-200",
  personalization: "bg-violet-100 dark:bg-violet-500/15 border-violet-300 dark:border-violet-500/30 text-violet-800 dark:text-violet-200",
};

function getColor(techniqueId: string): string {
  return TECHNIQUE_COLORS[techniqueId] ?? "bg-brand-50 dark:bg-brand/15 border-brand/30 text-brand dark:text-brand-light";
}

export default function HighlightedText({ text, highlights }: Props) {
  const [active, setActive] = useState<Highlight | null>(null);
  const sorted = [...highlights].sort((a, b) => a.start - b.start);
  const segments: { text: string; highlight?: Highlight }[] = [];

  let cursor = 0;
  for (const h of sorted) {
    if (h.start > cursor) segments.push({ text: text.slice(cursor, h.start) });
    segments.push({ text: text.slice(h.start, h.end), highlight: h });
    cursor = Math.max(cursor, h.end);
  }
  if (cursor < text.length) segments.push({ text: text.slice(cursor) });

  return (
    <div className="card p-6 relative">
      <h3 className="section-title mb-4">
        <Highlighter size={15} /> Explainable Highlights
      </h3>
      <div className="text-sm leading-relaxed whitespace-pre-wrap text-surface-600">
        {segments.map((seg, i) =>
          seg.highlight ? (
            <span
              key={i}
              onMouseEnter={() => setActive(seg.highlight!)}
              onMouseLeave={() => setActive(null)}
              className={`inline border-b cursor-help px-0.5 rounded-sm transition-all duration-200 ${getColor(seg.highlight.technique_id)}`}
            >
              {seg.text}
            </span>
          ) : (
            <span key={i}>{seg.text}</span>
          ),
        )}
      </div>

      <AnimatePresence>
        {active && (
          <motion.div
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="absolute bottom-full left-4 mb-2 max-w-sm bg-white dark:bg-surface-200 border border-surface-200 rounded-2xl px-4 py-3 shadow-lg z-10"
          >
            <p className="text-xs font-semibold text-brand">{active.technique}</p>
            <p className="text-xs text-surface-600 mt-1 leading-relaxed">{active.explanation}</p>
            <p className="text-[10px] text-surface-400 mt-1.5 font-mono">
              confidence {Math.round(active.confidence * 100)}%
            </p>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
