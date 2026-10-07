import { useEffect, useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { History as HistoryIcon, Trash2, Search, Filter, Eye, Loader2 } from "lucide-react";
import { api } from "../services/api";
import type { HistoryItem, AnalysisResult } from "../types/analysis";
import { riskColor } from "../utils/risk";
import RiskGauge from "../components/RiskGauge";
import TechniqueCard from "../components/TechniqueCard";
import EmotionChart from "../components/EmotionChart";
import HighlightedText from "../components/HighlightedText";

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
        <button onClick={() => setSelected(null)} className="btn-ghost text-sm">
          &larr; Back to History
        </button>
        <div className="glass-card p-6">
          <RiskGauge
            score={selected.risk.score}
            level={selected.risk.level}
            meaning={selected.risk.meaning}
          />
        </div>
        {selected.highlights.length > 0 && (
          <HighlightedText text={selected.text} highlights={selected.highlights} />
        )}
        {selected.techniques.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {selected.techniques.map((t, i) => (
              <TechniqueCard key={t.id} technique={t} index={i} />
            ))}
          </div>
        )}
        <EmotionChart emotion={selected.emotion} />
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-extrabold text-white tracking-tight flex items-center gap-2">
            <HistoryIcon size={22} /> History
          </h1>
          <p className="text-sm text-gray-400 mt-0.5">{total} analyses stored</p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3 flex-wrap">
        <div className="relative flex-1 max-w-xs">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search..."
            className="w-full bg-ink-800 border border-ink-700 rounded-lg pl-8 pr-3 py-2 text-sm text-gray-200 placeholder:text-gray-600 outline-none focus:border-accent/50"
          />
        </div>
        <div className="relative">
          <Filter size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
          <select
            value={levelFilter}
            onChange={(e) => setLevelFilter(e.target.value)}
            className="bg-ink-800 border border-ink-700 rounded-lg pl-8 pr-8 py-2 text-sm text-gray-200 outline-none appearance-none cursor-pointer focus:border-accent/50"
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

      {/* List */}
      {loading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="animate-spin text-accent" size={28} />
        </div>
      ) : items.length === 0 ? (
        <div className="glass-card p-12 text-center text-gray-500">
          No analyses found.
        </div>
      ) : (
        <div className="space-y-2">
          <AnimatePresence>
            {items.map((item, i) => (
              <motion.div
                key={item.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, x: -20 }}
                transition={{ delay: i * 0.03 }}
                className="glass-card-hover p-4 flex items-center gap-4"
              >
                <div className="shrink-0 w-10 text-center">
                  <span className={`text-sm font-bold font-mono ${riskColor(item.risk_level)}`}>
                    {item.risk_score}
                  </span>
                  <p className={`text-[9px] uppercase font-bold ${riskColor(item.risk_level)}`}>
                    {item.risk_level}
                  </p>
                </div>

                <div className="flex-1 min-w-0">
                  <p className="text-sm text-gray-200 truncate">{item.preview}</p>
                  <div className="flex items-center gap-2 mt-1 text-[11px] text-gray-500">
                    <span>{new Date(item.created_at).toLocaleString()}</span>
                    <span>•</span>
                    <span>{item.techniques.length} techniques</span>
                    <span>•</span>
                    <span>{item.intent}</span>
                  </div>
                </div>

                <div className="flex items-center gap-1 shrink-0">
                  <button
                    onClick={() => viewItem(item.id)}
                    className="p-2 rounded-lg hover:bg-ink-800 text-gray-500 hover:text-accent transition-colors"
                    title="View"
                  >
                    {viewLoading ? <Loader2 size={14} className="animate-spin" /> : <Eye size={14} />}
                  </button>
                  <button
                    onClick={() => deleteItem(item.id)}
                    className="p-2 rounded-lg hover:bg-ink-800 text-gray-500 hover:text-risk-high transition-colors"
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
