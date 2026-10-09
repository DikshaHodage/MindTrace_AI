import { useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Search,
  Trash2,
  FileText,
  Loader2,
  AlertCircle,
  Crosshair,
  Target,
  Tag,
  Link as LinkIcon,
  MessageSquare,
  BarChart3,
  Activity,
  CheckCircle2,
} from "lucide-react";
import { api } from "../services/api";
import type { AnalysisResult, DemoExample } from "../types/analysis";
import RiskGauge from "../components/RiskGauge";
import TechniqueCard from "../components/TechniqueCard";
import EmotionChart from "../components/EmotionChart";
import HighlightedText from "../components/HighlightedText";
import RecommendationPanel from "../components/RecommendationPanel";
import FeedbackWidget from "../components/FeedbackWidget";
import { riskColor, riskBgSoft, riskBorder } from "../utils/risk";

const MAX_CHARS = 10_000;

export default function Analyze() {
  const [text, setText] = useState("");
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [examples, setExamples] = useState<DemoExample[]>([]);
  const [saved, setSaved] = useState(false);

  const handleAnalyze = useCallback(async () => {
    const trimmed = text.trim();
    if (!trimmed) return;
    setLoading(true);
    setError("");
    setResult(null);
    setSaved(false);
    try {
      const r = await api.analyze(trimmed);
      setResult(r);
      if (r.id) setSaved(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Analysis failed");
    } finally {
      setLoading(false);
    }
  }, [text]);

  const loadExample = async () => {
    let ex = examples;
    if (!ex.length) {
      try { ex = await api.examples(); setExamples(ex); } catch { return; }
    }
    setText(ex[Math.floor(Math.random() * ex.length)].text);
    setResult(null);
    setError("");
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold text-surface-900 tracking-tight">Analyze Message</h1>
        <p className="text-surface-500 mt-1">Paste any message, email, ad, or social post to reveal persuasion patterns.</p>
      </div>

      {/* Input */}
      <div className="card p-6 space-y-4">
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value.slice(0, MAX_CHARS))}
          onKeyDown={(e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) handleAnalyze(); }}
          placeholder="Paste a message to analyze..."
          rows={5}
          className="w-full bg-surface-100 dark:bg-surface-200 rounded-xl border border-surface-200 focus:border-brand focus:ring-2 focus:ring-brand/20 outline-none px-4 py-3.5 text-sm text-surface-800 placeholder:text-surface-400 resize-y min-h-[120px] transition-all duration-200"
        />
        <div className="flex items-center justify-between flex-wrap gap-3">
          <span className="text-xs text-surface-400 font-mono">{text.length.toLocaleString()} / {MAX_CHARS.toLocaleString()}</span>
          <div className="flex items-center gap-2">
            <button onClick={loadExample} className="btn-ghost text-sm flex items-center gap-1.5"><FileText size={14} /> Example</button>
            <button onClick={() => { setText(""); setResult(null); setError(""); }} className="btn-ghost text-sm flex items-center gap-1.5"><Trash2 size={14} /> Clear</button>
            <button onClick={handleAnalyze} disabled={loading || !text.trim()} className="btn-primary text-sm flex items-center gap-2 disabled:opacity-40 disabled:cursor-not-allowed disabled:shadow-none">
              {loading ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />}
              Analyze
            </button>
          </div>
        </div>
      </div>

      {/* Error */}
      <AnimatePresence>
        {error && (
          <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className="flex items-center gap-3 bg-red-50 dark:bg-red-500/10 border border-red-200 dark:border-red-500/20 rounded-2xl px-5 py-4 text-sm text-risk-high">
            <AlertCircle size={18} /> {error}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Loading */}
      <AnimatePresence>
        {loading && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="card p-14 flex flex-col items-center gap-4">
            <Loader2 size={36} className="animate-spin text-brand" />
            <p className="text-sm text-surface-400">Analyzing communication patterns...</p>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Saved confirmation */}
      <AnimatePresence>
        {saved && result?.id && (
          <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className="flex items-center gap-2 bg-emerald-50 dark:bg-emerald-500/10 border border-emerald-200 dark:border-emerald-500/20 rounded-2xl px-5 py-3 text-sm text-mint">
            <CheckCircle2 size={16} /> Analysis saved to history (#{result.id})
          </motion.div>
        )}
      </AnimatePresence>

      {result && <AnalysisResults result={result} />}
    </div>
  );
}

function AnalysisResults({ result }: { result: AnalysisResult }) {
  return (
    <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
      {/* Risk + Profile */}
      <div className="grid grid-cols-1 md:grid-cols-[auto_1fr] gap-6">
        <div className="card p-6 flex justify-center">
          <RiskGauge score={result.risk.score} level={result.risk.level} meaning={result.risk.meaning} />
        </div>
        <div className="card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="section-title">Communication Profile</h3>
            {result.language && result.language.code !== "en" && (
              <span className="text-[10px] font-bold uppercase tracking-wider bg-brand/10 text-brand px-2.5 py-1 rounded-full">
                {result.language.name}
              </span>
            )}
          </div>
          <div className="grid grid-cols-2 gap-x-6 gap-y-3">
            <ProfileRow label="Influence Style" value={result.profile.influence_style} />
            <ProfileRow label="Tone" value={result.profile.tone} />
            <ProfileRow label="Likely Strategy" value={result.profile.likely_strategy} />
            <ProfileRow label="Target Behavior" value={result.profile.target_behavior} />
            <ProfileRow label="Emotional Intensity" value={`${result.profile.emotional_intensity}%`} highlight />
            <ProfileRow label="Action Pressure" value={`${result.profile.action_pressure}%`} highlight />
          </div>
        </div>
      </div>

      {/* Explanation */}
      <div className="card p-6">
        <h3 className="section-title mb-3"><MessageSquare size={15} /> Explanation</h3>
        <p className="text-sm text-surface-600 leading-relaxed">{result.explanation}</p>
      </div>

      {result.highlights.length > 0 && <HighlightedText text={result.text} highlights={result.highlights} />}

      {/* Techniques */}
      {result.techniques.length > 0 && (
        <div>
          <h3 className="section-title mb-4">
            <AlertCircle size={15} className="text-risk-elevated" />
            Detected Techniques ({result.techniques.length})
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {result.techniques.map((t, i) => <TechniqueCard key={t.id} technique={t} index={i} />)}
          </div>
        </div>
      )}

      <EmotionChart emotion={result.emotion} />

      {/* Intent + Target Action + Entities */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="card p-6 space-y-3">
          <h3 className="section-title"><Crosshair size={15} /> Intent</h3>
          <p className="text-xl font-bold text-brand">{result.intent.label}</p>
          <p className="text-xs text-surface-500 leading-relaxed">{result.intent.summary}</p>
          <div className="flex items-center gap-3 text-xs">
            <span className="text-surface-400">Domain: <span className="text-surface-600">{result.intent.domain}</span></span>
            <span className="font-mono text-brand/70">{Math.round(result.intent.confidence * 100)}%</span>
          </div>
        </div>
        <div className="card p-6 space-y-3">
          <h3 className="section-title"><Target size={15} /> Target Action</h3>
          <p className="text-xl font-bold text-mint">{result.target_action.action}</p>
          <p className="text-xs text-surface-500 leading-relaxed">{result.target_action.description}</p>
          {result.target_action.secondary.length > 0 && (
            <p className="text-xs text-surface-400">Also: {result.target_action.secondary.join(", ")}</p>
          )}
        </div>
        <div className="card p-6 space-y-3">
          <h3 className="section-title"><Tag size={15} /> Entities ({result.entities.length})</h3>
          {result.entities.length > 0 ? (
            <div className="space-y-1.5 max-h-40 overflow-y-auto">
              {result.entities.map((e, i) => (
                <div key={i} className="flex items-center gap-2 text-xs">
                  <span className="bg-surface-100 dark:bg-surface-200 text-surface-400 px-2 py-0.5 rounded-lg font-mono text-[10px]">{e.label}</span>
                  <span className="text-surface-600 truncate">{e.text}</span>
                </div>
              ))}
            </div>
          ) : <p className="text-xs text-surface-400">No entities detected.</p>}
        </div>
      </div>

      {/* URLs */}
      {result.urls.length > 0 && (
        <div className="card p-6 space-y-4">
          <h3 className="section-title"><LinkIcon size={15} /> URL Analysis</h3>
          {result.urls.map((u, i) => (
            <div key={i} className={`p-4 rounded-xl border ${riskBgSoft(u.risk_level)} ${riskBorder(u.risk_level)}`}>
              <div className="flex items-center gap-2 flex-wrap">
                <span className="font-mono text-xs text-surface-600 break-all">{u.url}</span>
                <span className={`text-xs font-bold ${riskColor(u.risk_level)}`}>{u.risk_level} ({u.risk_score})</span>
              </div>
              <p className="text-[11px] text-surface-400 mt-1.5">{u.note}</p>
              {u.indicators.length > 0 && (
                <div className="mt-2 space-y-0.5">
                  {u.indicators.map((ind, j) => (
                    <p key={j} className="text-xs text-surface-500">• {(ind as Record<string, string>).reason ?? JSON.stringify(ind)}</p>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Risk breakdown */}
      <div className="card p-6 space-y-4">
        <h3 className="section-title"><BarChart3 size={15} /> Risk Score Breakdown</h3>
        <div className="space-y-3">
          {result.risk.components.map((c) => (
            <div key={c.id} className="flex items-center gap-3 text-xs">
              <span className="w-36 text-surface-500 truncate">{c.name}</span>
              <div className="flex-1 h-2 bg-surface-200 rounded-full overflow-hidden">
                <div className="h-full bg-gradient-to-r from-brand to-brand-light rounded-full" style={{ width: `${Math.min(c.points / c.weight * 100, 100)}%` }} />
              </div>
              <span className="font-mono text-surface-600 w-14 text-right">{c.points.toFixed(1)}/{c.weight}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Signals */}
      {result.signals.filter((s) => s.level !== "none").length > 0 && (
        <div className="card p-6 space-y-4">
          <h3 className="section-title"><Activity size={15} /> Linguistic Signals</h3>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            {result.signals.filter((s) => s.level !== "none").map((s) => (
              <div key={s.id} className="bg-surface-100 dark:bg-surface-200 rounded-xl p-3">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs text-surface-700 font-medium">{s.name}</span>
                  <span className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded-full ${
                    s.level === "high" ? "text-risk-high bg-red-50 dark:bg-red-500/10"
                    : s.level === "medium" ? "text-risk-elevated bg-orange-50 dark:bg-orange-500/10"
                    : "text-risk-moderate bg-amber-50 dark:bg-amber-500/10"
                  }`}>{s.level}</span>
                </div>
                <p className="text-[11px] text-surface-400 mt-1">{s.display}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations */}
      {result.recommendations && <RecommendationPanel rec={result.recommendations} />}

      {/* Feedback */}
      <FeedbackWidget analysisId={result.id} />

      <div className="text-center space-y-1 pt-2">
        <p className="text-[11px] text-surface-400">{result.disclaimer}</p>
        <p className="text-[10px] text-surface-300 font-mono">
          Processed in {result.processing_ms.toFixed(0)}ms
          {result.language && ` · Language: ${result.language.name}`}
        </p>
      </div>
    </motion.div>
  );
}

function ProfileRow({ label, value, highlight }: { label: string; value: string; highlight?: boolean }) {
  return (
    <div>
      <span className="text-[11px] text-surface-400 uppercase tracking-wider">{label}</span>
      <p className={`text-sm mt-0.5 ${highlight ? "text-brand font-semibold" : "text-surface-700"}`}>{value}</p>
    </div>
  );
}
