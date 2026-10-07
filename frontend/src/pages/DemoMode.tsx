import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Play, Loader2, ChevronRight } from "lucide-react";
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
    <div className="max-w-6xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-white tracking-tight flex items-center gap-2">
          <Play size={22} /> Demo Mode
        </h1>
        <p className="text-sm text-gray-400 mt-1">
          Curated examples for live demonstration. Click any scenario to analyze.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-[320px_1fr] gap-6">
        {/* Example list */}
        <div className="space-y-2">
          {exLoading ? (
            <div className="flex justify-center py-8">
              <Loader2 className="animate-spin text-accent" size={24} />
            </div>
          ) : (
            examples.map((ex, i) => (
              <motion.button
                key={ex.id}
                initial={{ opacity: 0, x: -12 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.05 }}
                onClick={() => runDemo(ex)}
                className={`w-full text-left p-3 rounded-lg border transition-colors ${
                  selected?.id === ex.id
                    ? "border-accent/40 bg-accent/5"
                    : "border-ink-700 bg-ink-900/60 hover:border-ink-600"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-white">{ex.title}</span>
                  <ChevronRight size={14} className="text-gray-600" />
                </div>
                <p className="text-xs text-gray-500 mt-0.5">{ex.category}</p>
                <p className="text-xs text-gray-400 mt-1 line-clamp-2">{ex.text}</p>
                <div className="flex items-center gap-1.5 mt-1.5 flex-wrap">
                  {ex.expected.slice(0, 3).map((t) => (
                    <span key={t} className="text-[10px] text-gray-500 bg-ink-800 px-1.5 py-0.5 rounded">
                      {t}
                    </span>
                  ))}
                  {ex.expected.length > 3 && (
                    <span className="text-[10px] text-gray-600">+{ex.expected.length - 3}</span>
                  )}
                </div>
              </motion.button>
            ))
          )}
        </div>

        {/* Result */}
        <div>
          {loading && (
            <div className="glass-card p-12 flex flex-col items-center gap-3">
              <Loader2 size={28} className="animate-spin text-accent" />
              <p className="text-sm text-gray-400">Running analysis...</p>
            </div>
          )}
          {!loading && !result && (
            <div className="glass-card p-12 text-center text-gray-500">
              Click an example to run the analysis.
            </div>
          )}
          {result && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-4">
              <div className="glass-card p-5 flex justify-center">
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
                <div className="grid grid-cols-1 gap-3">
                  {result.techniques.map((t, i) => (
                    <TechniqueCard key={t.id} technique={t} index={i} />
                  ))}
                </div>
              )}
              <EmotionChart emotion={result.emotion} />
              <div className="glass-card p-4">
                <p className="text-sm text-gray-300">{result.explanation}</p>
              </div>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
}
