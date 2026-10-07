import { useEffect, useState } from "react";
import { Settings as SettingsIcon, Loader2, Trash2 } from "lucide-react";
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
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-white tracking-tight flex items-center gap-2">
          <SettingsIcon size={22} /> Settings
        </h1>
      </div>

      {/* System info */}
      <div className="glass-card p-6 space-y-4">
        <h3 className="font-semibold text-white">System Status</h3>
        {loading ? (
          <Loader2 className="animate-spin text-accent" size={20} />
        ) : health ? (
          <div className="space-y-2 text-sm">
            <Row label="Version" value={String(health.version ?? "—")} />
            <Row label="Database" value={String(health.database ?? "—")} />
            <Row label="NER Engine" value={String((health.ner as Record<string, unknown>)?.status ?? "—")} />
            <Row label="Baseline Models" value={models.baseline_loaded ? "Loaded" : "Not loaded"} />
            <Row label="Transformer" value={models.transformer_loaded ? "Loaded" : "Not loaded"} />
            <Row label="Emotion Model" value={models.emotion_loaded ? "Loaded" : "Not loaded"} />
          </div>
        ) : (
          <p className="text-sm text-risk-high">Backend not reachable</p>
        )}
      </div>

      {/* Clear history */}
      <div className="glass-card p-6 space-y-4">
        <h3 className="font-semibold text-white">Data Management</h3>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-gray-300">Clear All History</p>
            <p className="text-xs text-gray-500">Permanently delete all stored analysis results.</p>
          </div>
          <button
            onClick={clearHistory}
            disabled={clearing || cleared}
            className="flex items-center gap-2 px-4 py-2 bg-risk-high/10 border border-risk-high/30 text-risk-high text-sm rounded-lg hover:bg-risk-high/20 transition-colors disabled:opacity-40"
          >
            {clearing ? (
              <Loader2 size={14} className="animate-spin" />
            ) : (
              <Trash2 size={14} />
            )}
            {cleared ? "Cleared" : "Clear All"}
          </button>
        </div>
      </div>

      {/* API info */}
      <div className="glass-card p-6 space-y-3">
        <h3 className="font-semibold text-white">API Configuration</h3>
        <div className="text-sm">
          <Row label="Backend URL" value={import.meta.env.VITE_API_URL ?? "http://localhost:8000"} />
        </div>
      </div>
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between py-1 border-b border-ink-800 last:border-0">
      <span className="text-gray-400">{label}</span>
      <span className="text-gray-200 font-mono text-xs">{value}</span>
    </div>
  );
}
