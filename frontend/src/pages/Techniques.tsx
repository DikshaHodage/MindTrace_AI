import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { BookOpen, Loader2, AlertTriangle } from "lucide-react";
import { api } from "../services/api";
import type { TechniqueCatalogItem } from "../types/analysis";

const severityLabel = (s: number) => {
  if (s >= 0.8) return { text: "Critical", cls: "text-risk-critical bg-risk-critical/10" };
  if (s >= 0.6) return { text: "High", cls: "text-risk-high bg-risk-high/10" };
  if (s >= 0.4) return { text: "Elevated", cls: "text-risk-elevated bg-risk-elevated/10" };
  return { text: "Moderate", cls: "text-risk-moderate bg-risk-moderate/10" };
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
    <div className="max-w-6xl mx-auto space-y-8">
      <motion.div
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-3xl font-extrabold text-surface-900 tracking-tight flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-dark to-brand flex items-center justify-center">
            <BookOpen size={20} className="text-white" />
          </div>
          Techniques Library
        </h1>
        <p className="text-surface-500 mt-2">
          15 manipulation and persuasion techniques MINDTRACE can detect.
        </p>
      </motion.div>

      {loading ? (
        <div className="flex justify-center py-16">
          <Loader2 className="animate-spin text-brand" size={32} />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {items.map((tech, i) => {
            const sev = severityLabel(tech.severity);
            return (
              <motion.div
                key={tech.id}
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.04 }}
                className="card p-6 space-y-4"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3">
                    <div className="w-9 h-9 rounded-xl bg-orange-50 dark:bg-orange-500/10 flex items-center justify-center shrink-0 mt-0.5">
                      <AlertTriangle size={16} className="text-risk-elevated" />
                    </div>
                    <div>
                      <h3 className="font-bold text-surface-800">{tech.name}</h3>
                      {tech.full_name !== tech.name && (
                        <p className="text-xs text-surface-400 mt-0.5">{tech.full_name}</p>
                      )}
                    </div>
                  </div>
                  <span className={`text-[10px] font-mono font-bold px-2.5 py-1 rounded-full shrink-0 ${sev.cls}`}>
                    {sev.text} {Math.round(tech.severity * 100)}%
                  </span>
                </div>
                <p className="text-sm text-surface-500 leading-relaxed">{tech.description}</p>
                <div className="flex items-center gap-3 text-[11px] text-surface-400">
                  <span className="uppercase tracking-wider bg-surface-100 dark:bg-surface-200 px-2 py-0.5 rounded-lg">{tech.category}</span>
                  <span className="text-surface-300">·</span>
                  <span>{tech.pattern_count} patterns</span>
                </div>
                {tech.target_emotions.length > 0 && (
                  <div className="flex items-center gap-1.5 flex-wrap">
                    <span className="text-[10px] text-surface-400">Targets:</span>
                    {tech.target_emotions.map((e) => (
                      <span
                        key={e}
                        className="text-[10px] bg-brand-50 dark:bg-brand/10 text-brand/70 px-2 py-0.5 rounded-full border border-brand/10"
                      >
                        {e}
                      </span>
                    ))}
                  </div>
                )}
                <div className="pt-3 border-t border-surface-200">
                  <p className="text-[11px] text-surface-400 font-semibold uppercase tracking-wider mb-1.5">
                    Example
                  </p>
                  <p className="text-xs text-surface-500 italic leading-relaxed">"{tech.example}"</p>
                </div>
              </motion.div>
            );
          })}
        </div>
      )}
    </div>
  );
}
