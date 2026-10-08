import { useEffect, useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { History as HistoryIcon, Trash2, Search, Filter, Eye, Loader2, ArrowLeft, MessageSquare, Crosshair, Target, Tag } from "lucide-react";
import { api } from "../services/api";
import type { HistoryItem, AnalysisResult } from "../types/analysis";
import { riskColor } from "../utils/risk";
import RiskGauge from "../components/RiskGauge";
import TechniqueCard from "../components/TechniqueCard";
import EmotionChart from "../components/EmotionChart";
import HighlightedText from "../components/HighlightedText";
import RecommendationPanel from "../components/RecommendationPanel";
import FeedbackWidget from "../components/FeedbackWidget";

export default function History() {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState("");
  const [levelFilter, setLevelFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState<AnalysisResult | null>(null);
  const [viewLoading, setViewLoading] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const r = await api.history({
        limit: 50,
        search: search || undefined,
        level: levelFilter || undefined,
      });
      setItems(r.items);
      setTotal(r.total);
    } catch {
      /* empty */
    } finally {
      setLoading(false);
    }
  }, [search, levelFilter]);

  useEffect(() => {
    load();
  }, [load]);

  const viewItem = async (id: number) => {
    setViewLoading(true);
    try {
      const r = await api.historyItem(id);
      setSelected(r);
    } catch {
      /* empty */
    } finally {
      setViewLoading(false);
    }
  };

  const deleteItem = async (id: number) => {
    await api.deleteHistory(id);
    setItems((prev) => prev.filter((i) => i.id !== id));
    setTotal((t) => t - 1);
    if (selected?.id === id) setSelected(null);
  };

  if (selected) {
    return (
      <div className="max-w-5xl mx-auto space-y-6">
        <button onClick={() => setSelected(null)} className="btn-ghost text-sm flex items-center gap-2">
          <ArrowLeft size={14} /> Back to History
        </button>

        {/* Risk + Profile */}
        <div className="grid grid-cols-1 md:grid-cols-[auto_1fr] gap-6">
          <div className="card p-6 flex justify-center">
            <RiskGauge score={selected.risk.score} level={selected.risk.level} meaning={selected.risk.meaning} />
          </div>
          <div className="card p-6 space-y-4">
            <h3 className="section-title">Communication Profile</h3>
            <div className="grid grid-cols-2 gap-x-6 gap-y-3">
              <div><span className="text-[11px] text-surface-400 uppercase tracking-wider">Influence Style</span><p className="text-sm mt-0.5 text-surface-700">{selected.profile.influence_style}</p></div>
              <div><span className="text-[11px] text-surface-400 uppercase tracking-wider">Tone</span><p className="text-sm mt-0.5 text-surface-700">{selected.profile.tone}</p></div>
              <div><span className="text-[11px] text-surface-400 uppercase tracking-wider">Likely Strategy</span><p className="text-sm mt-0.5 text-surface-700">{selected.profile.likely_strategy}</p></div>
              <div><span className="text-[11px] text-surface-400 uppercase tracking-wider">Target Behavior</span><p className="text-sm mt-0.5 text-surface-700">{selected.profile.target_behavior}</p></div>
              <div><span className="text-[11px] text-surface-400 uppercase tracking-wider">Emotional Intensity</span><p className="text-sm mt-0.5 text-brand font-semibold">{selected.profile.emotional_intensity}%</p></div>
              <div><span className="text-[11px] text-surface-400 uppercase tracking-wider">Action Pressure</span><p className="text-sm mt-0.5 text-brand font-semibold">{selected.profile.action_pressure}%</p></div>
            </div>
          </div>
        </div>

        {/* Explanation */}
        <div className="card p-6">
          <h3 className="section-title mb-3"><MessageSquare size={15} /> Explanation</h3>
          <p className="text-sm text-surface-600 leading-relaxed">{selected.explanation}</p>
        </div>

        {selected.highlights.length > 0 && (
          <HighlightedText text={selected.text} highlights={selected.highlights} />
        )}

        {selected.techniques.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {selected.techniques.map((t, i) => (
              <TechniqueCard key={t.id} technique={t} index={i} />
            ))}
          </div>
        )}

        <EmotionChart emotion={selected.emotion} />

        {/* Intent + Target Action + Entities */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          <div className="card p-6 space-y-3">
            <h3 className="section-title"><Crosshair size={15} /> Intent</h3>
            <p className="text-xl font-bold text-brand">{selected.intent.label}</p>
            <p className="text-xs text-surface-500 leading-relaxed">{selected.intent.summary}</p>
          </div>
          <div className="card p-6 space-y-3">
            <h3 className="section-title"><Target size={15} /> Target Action</h3>
            <p className="text-xl font-bold text-mint">{selected.target_action.action}</p>
            <p className="text-xs text-surface-500 leading-relaxed">{selected.target_action.description}</p>
          </div>
          <div className="card p-6 space-y-3">
            <h3 className="section-title"><Tag size={15} /> Entities ({selected.entities.length})</h3>
            {selected.entities.length > 0 ? (
              <div className="space-y-1.5 max-h-40 overflow-y-auto">
                {selected.entities.map((e, i) => (
                  <div key={i} className="flex items-center gap-2 text-xs">
                    <span className="bg-surface-100 dark:bg-surface-200 text-surface-400 px-2 py-0.5 rounded-lg font-mono text-[10px]">{e.label}</span>
                    <span className="text-surface-600 truncate">{e.text}</span>
                  </div>
                ))}
              </div>
            ) : <p className="text-xs text-surface-400">No entities detected.</p>}
          </div>
        </div>

        {/* Recommendations */}
        {selected.recommendations && <RecommendationPanel rec={selected.recommendations} />}

        {/* Feedback */}
        <FeedbackWidget analysisId={selected.id} />
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      <motion.div
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center justify-between flex-wrap gap-3"
      >
        <div>
          <h1 className="text-3xl font-extrabold text-surface-900 tracking-tight flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-dark to-brand flex items-center justify-center">
              <HistoryIcon size={20} className="text-white" />
            </div>
            History
          </h1>
          <p className="text-surface-500 mt-2">{total} analyses stored</p>
        </div>
      </motion.div>

      <div className="flex items-center gap-3 flex-wrap">
        <div className="relative flex-1 max-w-xs">
          <Search size={14} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-surface-400" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search..."
            className="w-full bg-surface-100 dark:bg-surface-200 border border-surface-200 rounded-xl pl-9 pr-4 py-2.5 text-sm text-surface-800 placeholder:text-surface-400 outline-none focus:border-brand focus:ring-2 focus:ring-brand/20 transition-all"
          />
        </div>
        <div className="relative">
          <Filter size={14} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-surface-400" />
          <select
            value={levelFilter}
            onChange={(e) => setLevelFilter(e.target.value)}
            className="bg-surface-100 dark:bg-surface-200 border border-surface-200 rounded-xl pl-9 pr-8 py-2.5 text-sm text-surface-800 outline-none appearance-none cursor-pointer focus:border-brand transition-all"
          >
            <option value="">All Levels</option>
            {["LOW", "MODERATE", "ELEVATED", "HIGH", "CRITICAL"].map((l) => (
              <option key={l} value={l}>
                {l}
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <Loader2 className="animate-spin text-brand" size={32} />
        </div>
      ) : items.length === 0 ? (
        <div className="card p-16 text-center text-surface-400">
          No analyses found.
        </div>
      ) : (
        <div className="space-y-3">
          <AnimatePresence>
            {items.map((item, i) => (
              <motion.div
                key={item.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, x: -20 }}
                transition={{ delay: i * 0.03 }}
                className="card-hover p-5 flex items-center gap-4"
              >
                <div className="shrink-0 w-12 text-center">
                  <span className={`text-lg font-bold font-mono ${riskColor(item.risk_level)}`}>
                    {item.risk_score}
                  </span>
                  <p className={`text-[9px] uppercase font-bold mt-0.5 ${riskColor(item.risk_level)}`}>
                    {item.risk_level}
                  </p>
                </div>

                <div className="flex-1 min-w-0">
                  <p className="text-sm text-surface-700 truncate">{item.preview}</p>
                  <div className="flex items-center gap-2 mt-1.5 text-[11px] text-surface-400">
                    <span>{new Date(item.created_at).toLocaleString()}</span>
                    <span className="text-surface-300">·</span>
                    <span>{item.techniques.length} techniques</span>
                    <span className="text-surface-300">·</span>
                    <span className="text-brand/60">{item.intent}</span>
                  </div>
                </div>

                <div className="flex items-center gap-1 shrink-0">
                  <button
                    onClick={() => viewItem(item.id)}
                    className="p-2.5 rounded-xl hover:bg-brand-50 dark:hover:bg-brand/10 text-surface-400 hover:text-brand transition-all"
                    title="View"
                  >
                    {viewLoading ? <Loader2 size={14} className="animate-spin" /> : <Eye size={14} />}
                  </button>
                  <button
                    onClick={() => deleteItem(item.id)}
                    className="p-2.5 rounded-xl hover:bg-risk-high/10 text-surface-400 hover:text-risk-high transition-all"
                    title="Delete"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      )}
    </div>
  );
}
