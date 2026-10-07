import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { BookOpen, Loader2 } from "lucide-react";
import { api } from "../services/api";
import type { TechniqueCatalogItem } from "../types/analysis";

const severityLabel = (s: number) => {
  if (s >= 0.8) return { text: "Critical", cls: "text-risk-critical" };
  if (s >= 0.6) return { text: "High", cls: "text-risk-high" };
  if (s >= 0.4) return { text: "Elevated", cls: "text-risk-elevated" };
  return { text: "Moderate", cls: "text-risk-moderate" };
};

export default function Techniques() {
  const [items, setItems] = useState<TechniqueCatalogItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .techniques()
      .then(setItems)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-white tracking-tight flex items-center gap-2">
          <BookOpen size={22} /> Techniques Library
        </h1>
        <p className="text-sm text-gray-400 mt-1">
          15 manipulation and persuasion techniques MINDTRACE can detect.
        </p>
      </div>

      {loading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="animate-spin text-accent" size={28} />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {items.map((tech, i) => {
            const sev = severityLabel(tech.severity);
            return (
              <motion.div
                key={tech.id}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.04 }}
                className="glass-card p-5 space-y-3"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-semibold text-white">{tech.name}</h3>
                    {tech.full_name !== tech.name && (
                      <p className="text-xs text-gray-500">{tech.full_name}</p>
                    )}
                  </div>
                  <span className={`text-xs font-mono font-bold ${sev.cls}`}>
                    {sev.text} ({Math.round(tech.severity * 100)}%)
                  </span>
                </div>
                <p className="text-sm text-gray-400 leading-relaxed">{tech.description}</p>
                <div className="flex items-center gap-3 text-[11px] text-gray-500">
                  <span className="uppercase tracking-wider">{tech.category}</span>
                  <span>|</span>
                  <span>{tech.pattern_count} patterns</span>
                </div>
                {tech.target_emotions.length > 0 && (
                  <div className="flex items-center gap-1.5 flex-wrap">
                    <span className="text-[10px] text-gray-500">Targets:</span>
                    {tech.target_emotions.map((e) => (
                      <span
                        key={e}
                        className="text-[10px] bg-ink-800 text-gray-400 px-1.5 py-0.5 rounded"
                      >
                        {e}
                      </span>
                    ))}
                  </div>
                )}
                <div className="pt-2 border-t border-ink-700">
                  <p className="text-[11px] text-gray-500 font-semibold uppercase tracking-wider mb-1">
                    Example
                  </p>
                  <p className="text-xs text-gray-400 italic">"{tech.example}"</p>
                </div>
              </motion.div>
            );
          })}
        </div>
      )}
    </div>
  );
}
