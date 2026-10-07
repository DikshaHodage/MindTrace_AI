import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import type { Highlight } from "../types/analysis";

interface Props {
  text: string;
  highlights: Highlight[];
}

const TECHNIQUE_COLORS: Record<string, string> = {
  fomo: "bg-amber-500/20 border-amber-500/40 text-amber-200",
  urgency: "bg-red-500/20 border-red-500/40 text-red-200",
  scarcity: "bg-orange-500/20 border-orange-500/40 text-orange-200",
  fear_appeal: "bg-rose-500/20 border-rose-500/40 text-rose-200",
  guilt: "bg-purple-500/20 border-purple-500/40 text-purple-200",
  flattery: "bg-pink-500/20 border-pink-500/40 text-pink-200",
  social_proof: "bg-blue-500/20 border-blue-500/40 text-blue-200",
  authority: "bg-indigo-500/20 border-indigo-500/40 text-indigo-200",
  status: "bg-yellow-500/20 border-yellow-500/40 text-yellow-200",
  threat: "bg-red-600/20 border-red-600/40 text-red-300",
  emotional_pressure: "bg-fuchsia-500/20 border-fuchsia-500/40 text-fuchsia-200",
  repetition: "bg-teal-500/20 border-teal-500/40 text-teal-200",
  excessive_certainty: "bg-cyan-500/20 border-cyan-500/40 text-cyan-200",
  reward_appeal: "bg-emerald-500/20 border-emerald-500/40 text-emerald-200",
  personalization: "bg-violet-500/20 border-violet-500/40 text-violet-200",
};

function getColor(techniqueId: string): string {
  return TECHNIQUE_COLORS[techniqueId] ?? "bg-accent/20 border-accent/40 text-accent";
}

export default function HighlightedText({ text, highlights }: Props) {
  const [active, setActive] = useState<Highlight | null>(null);
  const sorted = [...highlights].sort((a, b) => a.start - b.start);
  const segments: { text: string; highlight?: Highlight }[] = [];

  let cursor = 0;
  for (const h of sorted) {
    if (h.start > cursor) {
      segments.push({ text: text.slice(cursor, h.start) });
    }
    segments.push({ text: text.slice(h.start, h.end), highlight: h });
    cursor = Math.max(cursor, h.end);
  }
  if (cursor < text.length) {
    segments.push({ text: text.slice(cursor) });
  }

  return (
    <div className="glass-card p-5 relative">
      <h3 className="font-semibold text-white text-sm mb-3">Explainable Highlights</h3>
      <div className="text-sm leading-relaxed whitespace-pre-wrap">
        {segments.map((seg, i) =>
          seg.highlight ? (
            <span
              key={i}
              onMouseEnter={() => setActive(seg.highlight!)}
              onMouseLeave={() => setActive(null)}
              className={`inline border-b cursor-help px-0.5 rounded-sm ${getColor(seg.highlight.technique_id)}`}
            >
              {seg.text}
            </span>
          ) : (
            <span key={i} className="text-gray-300">
              {seg.text}
            </span>
          ),
        )}
      </div>

      <AnimatePresence>
        {active && (
          <motion.div
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="absolute bottom-full left-4 mb-2 max-w-xs bg-ink-800 border border-ink-600 rounded-lg px-3 py-2 shadow-lg z-10"
          >
            <p className="text-xs font-semibold text-accent">{active.technique}</p>
            <p className="text-xs text-gray-300 mt-0.5">{active.explanation}</p>
            <p className="text-[10px] text-gray-500 mt-1 font-mono">
              confidence {Math.round(active.confidence * 100)}%
            </p>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
