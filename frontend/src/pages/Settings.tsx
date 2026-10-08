import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Settings as SettingsIcon, Loader2, Trash2, Server, Database, Cpu } from "lucide-react";
import { api } from "../services/api";

export default function Settings() {
  const [health, setHealth] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);
  const [clearing, setClearing] = useState(false);
  const [cleared, setCleared] = useState(false);

  useEffect(() => {
    api
      .health()
      .then(setHealth)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const clearHistory = async () => {
    setClearing(true);
    try {
      await api.clearHistory();
      setCleared(true);
    } catch {
      /* empty */
    } finally {
      setClearing(false);
    }
  };

  const models = (health?.models ?? {}) as Record<string, unknown>;

  return (
    <div className="max-w-3xl mx-auto space-y-8">
      <motion.div
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-3xl font-extrabold text-surface-900 tracking-tight flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-dark to-brand flex items-center justify-center">
            <SettingsIcon size={20} className="text-white" />
          </div>
          Settings
        </h1>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="card p-6 space-y-5"
      >
        <h3 className="section-title">
          <Server size={15} /> System Status
        </h3>
        {loading ? (
          <Loader2 className="animate-spin text-brand" size={22} />
        ) : health ? (
          <div className="space-y-1">
            <Row label="Version" value={String(health.version ?? "—")} />
            <Row label="Database" value={String(health.database ?? "—")} icon={<Database size={12} className="text-surface-400" />} />
            <Row label="NER Engine" value={String((health.ner as Record<string, unknown>)?.status ?? "—")} />
            <Row label="Baseline Models" value={models.baseline_loaded ? "Loaded" : "Not loaded"} status={!!models.baseline_loaded} />
            <Row label="Transformer" value={models.transformer_loaded ? "Loaded" : "Not loaded"} status={!!models.transformer_loaded} icon={<Cpu size={12} className="text-surface-400" />} />
            <Row label="Emotion Model" value={models.emotion_loaded ? "Loaded" : "Not loaded"} status={!!models.emotion_loaded} />
          </div>
        ) : (
          <p className="text-sm text-risk-high">Backend not reachable</p>
        )}
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="card p-6 space-y-4"
      >
        <h3 className="section-title">Data Management</h3>
        <div className="flex items-center justify-between gap-4">
          <div>
            <p className="text-sm text-surface-700">Clear All History</p>
            <p className="text-xs text-surface-400 mt-0.5">Permanently delete all stored analysis results.</p>
          </div>
          <button
            onClick={clearHistory}
            disabled={clearing || cleared}
            className="flex items-center gap-2 px-5 py-2.5 bg-risk-high/10 border border-risk-high/20 text-risk-high text-sm rounded-xl hover:bg-risk-high/20 transition-all duration-300 disabled:opacity-40 shrink-0"
          >
            {clearing ? (
              <Loader2 size={14} className="animate-spin" />
            ) : (
              <Trash2 size={14} />
            )}
            {cleared ? "Cleared" : "Clear All"}
          </button>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="card p-6 space-y-4"
      >
        <h3 className="section-title">API Configuration</h3>
        <Row label="Backend URL" value={import.meta.env.VITE_API_URL ?? "http://localhost:8000"} />
      </motion.div>
    </div>
  );
}

function Row({ label, value, status, icon }: { label: string; value: string; status?: boolean; icon?: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between py-2.5 border-b border-surface-200 last:border-0">
      <div className="flex items-center gap-2">
        {icon}
        <span className="text-sm text-surface-500">{label}</span>
      </div>
      <div className="flex items-center gap-2">
        {status !== undefined && (
          <div className={`w-2 h-2 rounded-full ${status ? "bg-mint" : "bg-surface-300"}`} />
        )}
        <span className="text-sm text-surface-700 font-mono">{value}</span>
      </div>
    </div>
  );
}
