import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Play, Loader2, ChevronRight, Zap } from "lucide-react";
import { api } from "../services/api";
import type { DemoExample, AnalysisResult } from "../types/analysis";
import RiskGauge from "../components/RiskGauge";
import TechniqueCard from "../components/TechniqueCard";
import EmotionChart from "../components/EmotionChart";
import HighlightedText from "../components/HighlightedText";

export default function DemoMode() {
  const [examples, setExamples] = useState<DemoExample[]>([]);
  const [selected, setSelected] = useState<DemoExample | null>(null);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [exLoading, setExLoading] = useState(true);

  useEffect(() => {
    api
      .examples()
      .then((ex) => {
        setExamples(ex);
        if (ex.length > 0) setSelected(ex[0]);
      })
      .catch(() => {})
      .finally(() => setExLoading(false));
  }, []);

  const runDemo = async (example: DemoExample) => {
    setSelected(example);
    setLoading(true);
    setResult(null);
    try {
      const r = await api.analyze(example.text);
      setResult(r);
    } catch {
      /* empty */
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <motion.div
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-3xl font-extrabold text-surface-900 tracking-tight flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-mint to-emerald-400 flex items-center justify-center">
            <Zap size={20} className="text-white" />
          </div>
          Demo Mode
        </h1>
        <p className="text-surface-500 mt-2">
          Curated examples for live demonstration. Click any scenario to analyze.
        </p>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-[340px_1fr] gap-6">
        <div className="space-y-2">
          {exLoading ? (
            <div className="flex justify-center py-12">
              <Loader2 className="animate-spin text-brand" size={28} />
            </div>
          ) : (
            examples.map((ex, i) => (
              <motion.button
                key={ex.id}
                initial={{ opacity: 0, x: -16 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.05 }}
                onClick={() => runDemo(ex)}
                className={`w-full text-left p-4 rounded-2xl border transition-all duration-300 ${
                  selected?.id === ex.id
                    ? "border-brand/30 bg-brand-50 dark:bg-brand/5 shadow-md"
                    : "border-surface-200 bg-white dark:bg-surface-100 hover:border-surface-300 dark:hover:border-surface-300"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-surface-800">{ex.title}</span>
                  <ChevronRight size={14} className={`transition-colors ${selected?.id === ex.id ? "text-brand" : "text-surface-300"}`} />
                </div>
                <p className="text-[11px] text-surface-400 mt-0.5 font-medium">{ex.category}</p>
                <p className="text-xs text-surface-500 mt-1.5 line-clamp-2 leading-relaxed">{ex.text}</p>
                <div className="flex items-center gap-1.5 mt-2 flex-wrap">
                  {ex.expected.slice(0, 3).map((t) => (
                    <span key={t} className="text-[10px] text-brand/60 bg-brand-50 dark:bg-brand/10 px-2 py-0.5 rounded-full border border-brand/10">
                      {t}
                    </span>
                  ))}
                  {ex.expected.length > 3 && (
                    <span className="text-[10px] text-surface-400">+{ex.expected.length - 3}</span>
                  )}
                </div>
              </motion.button>
            ))
          )}
        </div>

        <div>
          {loading && (
            <div className="card p-16 flex flex-col items-center gap-4">
              <Loader2 size={32} className="animate-spin text-brand" />
              <p className="text-sm text-surface-400">Running analysis...</p>
            </div>
          )}
          {!loading && !result && (
            <div className="card p-16 text-center">
              <Play size={40} className="text-surface-300 mx-auto mb-3" />
              <p className="text-surface-400">Click an example to run the analysis.</p>
            </div>
          )}
          {result && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-5">
              <div className="card p-6 flex justify-center">
                <RiskGauge
                  score={result.risk.score}
                  level={result.risk.level}
                  meaning={result.risk.meaning}
                />
              </div>
              {result.highlights.length > 0 && (
                <HighlightedText text={result.text} highlights={result.highlights} />
              )}
              {result.techniques.length > 0 && (
                <div className="grid grid-cols-1 gap-4">
                  {result.techniques.map((t, i) => (
                    <TechniqueCard key={t.id} technique={t} index={i} />
                  ))}
                </div>
              )}
              <EmotionChart emotion={result.emotion} />
              <div className="card p-5">
                <p className="text-sm text-surface-600 leading-relaxed">{result.explanation}</p>
              </div>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
}
