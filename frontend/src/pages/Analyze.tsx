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
} from "lucide-react";
import { api } from "../services/api";
import type { AnalysisResult, DemoExample } from "../types/analysis";
import RiskGauge from "../components/RiskGauge";
import TechniqueCard from "../components/TechniqueCard";
import EmotionChart from "../components/EmotionChart";
import HighlightedText from "../components/HighlightedText";
import { riskColor, riskBgSoft, riskBorder } from "../utils/risk";

const MAX_CHARS = 10_000;

export default function Analyze() {
  const [text, setText] = useState("");
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [examples, setExamples] = useState<DemoExample[]>([]);

  const handleAnalyze = useCallback(async () => {
    const trimmed = text.trim();
    if (!trimmed) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const r = await api.analyze(trimmed);
      setResult(r);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Analysis failed");
    } finally {
      setLoading(false);
    }
  }, [text]);

  const loadExample = async () => {
    let ex = examples;
    if (ex.length === 0) {
      try {
        ex = await api.examples();
        setExamples(ex);
      } catch {
        return;
      }
    }
    const pick = ex[Math.floor(Math.random() * ex.length)];
    setText(pick.text);
    setResult(null);
    setError("");
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-white tracking-tight">Analyze Message</h1>
        <p className="text-sm text-gray-400 mt-1">
          Paste any message, email, ad, or social post to reveal persuasion patterns.
        </p>
      </div>

      {/* Input */}
      <div className="glass-card p-5 space-y-3">
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value.slice(0, MAX_CHARS))}
          onKeyDown={(e) => {
            if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) handleAnalyze();
          }}
          placeholder="Paste a message to analyze..."
          rows={5}
          className="w-full bg-ink-800 rounded-lg border border-ink-700 focus:border-accent/50 focus:ring-1 focus:ring-accent/20 outline-none px-4 py-3 text-sm text-gray-200 placeholder:text-gray-600 resize-y min-h-[100px]"
        />
        <div className="flex items-center justify-between flex-wrap gap-2">
          <span className="text-xs text-gray-600 font-mono">
            {text.length} / {MAX_CHARS}
          </span>
          <div className="flex items-center gap-2">
            <button onClick={loadExample} className="btn-ghost text-sm flex items-center gap-1.5">
              <FileText size={14} /> Load Example
            </button>
            <button
              onClick={() => {
                setText("");
                setResult(null);
                setError("");
              }}
              className="btn-ghost text-sm flex items-center gap-1.5"
            >
              <Trash2 size={14} /> Clear
            </button>
            <button
              onClick={handleAnalyze}
              disabled={loading || !text.trim()}
              className="btn-primary text-sm flex items-center gap-2 disabled:opacity-40 disabled:cursor-not-allowed"
            >
              {loading ? (
                <Loader2 size={16} className="animate-spin" />
              ) : (
                <Search size={16} />
              )}
              Analyze Message
            </button>
          </div>
        </div>
      </div>

      {/* Error */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="flex items-center gap-2 bg-risk-high/10 border border-risk-high/30 rounded-lg px-4 py-3 text-sm text-risk-high"
          >
            <AlertCircle size={16} /> {error}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Loading */}
      <AnimatePresence>
        {loading && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="glass-card p-8 flex flex-col items-center gap-3"
          >
            <Loader2 size={32} className="animate-spin text-accent" />
            <p className="text-sm text-gray-400">Analyzing communication patterns...</p>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Results */}
      {result && <AnalysisResults result={result} />}
    </div>
  );
}

function AnalysisResults({ result }: { result: AnalysisResult }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      {/* Top row: Risk + Profile */}
      <div className="grid grid-cols-1 md:grid-cols-[auto_1fr] gap-6">
        <div className="glass-card p-6 flex justify-center">
          <RiskGauge
            score={result.risk.score}
            level={result.risk.level}
            meaning={result.risk.meaning}
          />
        </div>

        <div className="glass-card p-5 space-y-3">
          <h3 className="font-semibold text-white text-sm">Communication Profile</h3>
          <div className="grid grid-cols-2 gap-x-6 gap-y-2 text-sm">
            <ProfileRow label="Influence Style" value={result.profile.influence_style} />
            <ProfileRow label="Tone" value={result.profile.tone} />
            <ProfileRow label="Likely Strategy" value={result.profile.likely_strategy} />
            <ProfileRow label="Target Behavior" value={result.profile.target_behavior} />
            <ProfileRow
              label="Emotional Intensity"
              value={`${result.profile.emotional_intensity}%`}
            />
            <ProfileRow
              label="Action Pressure"
              value={`${result.profile.action_pressure}%`}
            />
          </div>
        </div>
      </div>

      {/* Explanation */}
      <div className="glass-card p-5">
        <h3 className="font-semibold text-white text-sm mb-2 flex items-center gap-2">
          <MessageSquare size={15} /> Explanation
        </h3>
        <p className="text-sm text-gray-300 leading-relaxed">{result.explanation}</p>
      </div>

      {/* Highlighted text */}
      {result.highlights.length > 0 && (
        <HighlightedText text={result.text} highlights={result.highlights} />
      )}

      {/* Techniques */}
      {result.techniques.length > 0 && (
        <div>
          <h3 className="font-semibold text-white text-sm mb-3">
            Detected Techniques ({result.techniques.length})
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {result.techniques.map((t, i) => (
              <TechniqueCard key={t.id} technique={t} index={i} />
            ))}
          </div>
        </div>
      )}

      {/* Emotion */}
      <EmotionChart emotion={result.emotion} />

      {/* Intent + Target Action + Entities */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Intent */}
        <div className="glass-card p-5 space-y-2">
          <h3 className="font-semibold text-white text-sm flex items-center gap-2">
            <Crosshair size={15} /> Intent
          </h3>
          <p className="text-lg font-bold text-accent">{result.intent.label}</p>
          <p className="text-xs text-gray-400">{result.intent.summary}</p>
          <div className="text-xs text-gray-500">
            Domain: <span className="text-gray-300">{result.intent.domain}</span>
          </div>
          <div className="text-xs text-gray-500 font-mono">
            {Math.round(result.intent.confidence * 100)}% confidence
          </div>
        </div>

        {/* Target Action */}
        <div className="glass-card p-5 space-y-2">
          <h3 className="font-semibold text-white text-sm flex items-center gap-2">
            <Target size={15} /> Target Action
          </h3>
          <p className="text-lg font-bold text-accent">{result.target_action.action}</p>
          <p className="text-xs text-gray-400">{result.target_action.description}</p>
          {result.target_action.secondary.length > 0 && (
            <p className="text-xs text-gray-500">
              Also: {result.target_action.secondary.join(", ")}
            </p>
          )}
        </div>

        {/* Entities */}
        <div className="glass-card p-5 space-y-2">
          <h3 className="font-semibold text-white text-sm flex items-center gap-2">
            <Tag size={15} /> Entities ({result.entities.length})
          </h3>
          {result.entities.length > 0 ? (
            <div className="space-y-1 max-h-40 overflow-y-auto">
              {result.entities.map((e, i) => (
                <div key={i} className="flex items-center gap-2 text-xs">
                  <span className="bg-ink-800 text-gray-500 px-1.5 py-0.5 rounded font-mono text-[10px]">
                    {e.label}
                  </span>
                  <span className="text-gray-300 truncate">{e.text}</span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs text-gray-500">No entities detected.</p>
          )}
        </div>
      </div>

      {/* URL analysis */}
      {result.urls.length > 0 && (
        <div className="glass-card p-5 space-y-3">
          <h3 className="font-semibold text-white text-sm flex items-center gap-2">
            <LinkIcon size={15} /> URL Analysis
          </h3>
          {result.urls.map((u, i) => (
            <div
              key={i}
              className={`p-3 rounded-lg border ${riskBgSoft(u.risk_level)} ${riskBorder(u.risk_level)}`}
            >
              <div className="flex items-center gap-2 flex-wrap">
                <span className="font-mono text-xs text-gray-300 break-all">{u.url}</span>
                <span className={`text-xs font-bold ${riskColor(u.risk_level)}`}>
                  {u.risk_level} ({u.risk_score})
                </span>
              </div>
              <p className="text-[11px] text-gray-500 mt-1">{u.note}</p>
              {u.indicators.length > 0 && (
                <div className="mt-2 space-y-0.5">
                  {u.indicators.map((ind, j) => (
                    <p key={j} className="text-xs text-gray-400">
                      • {(ind as Record<string, string>).reason ?? JSON.stringify(ind)}
                    </p>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Risk breakdown */}
      <div className="glass-card p-5 space-y-3">
        <h3 className="font-semibold text-white text-sm">Risk Score Breakdown</h3>
        <div className="space-y-2">
          {result.risk.components.map((c) => (
            <div key={c.id} className="flex items-center gap-3 text-xs">
              <span className="w-32 text-gray-400 truncate">{c.name}</span>
              <div className="flex-1 h-1.5 bg-ink-700 rounded-full overflow-hidden">
                <div
                  className="h-full bg-accent/60 rounded-full"
                  style={{ width: `${Math.min(c.points / c.weight * 100, 100)}%` }}
                />
              </div>
              <span className="font-mono text-gray-300 w-12 text-right">
                {c.points.toFixed(1)}/{c.weight}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Linguistic signals */}
      {result.signals.filter((s) => s.level !== "none").length > 0 && (
        <div className="glass-card p-5 space-y-3">
          <h3 className="font-semibold text-white text-sm">Linguistic Signals</h3>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {result.signals
              .filter((s) => s.level !== "none")
              .map((s) => (
                <div key={s.id} className="bg-ink-800 rounded-lg p-2.5">
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-gray-300">{s.name}</span>
                    <span
                      className={`text-[10px] font-mono font-bold ${
                        s.level === "high"
                          ? "text-risk-high"
                          : s.level === "medium"
                            ? "text-risk-elevated"
                            : "text-risk-moderate"
                      }`}
                    >
                      {s.display}
                    </span>
                  </div>
                </div>
              ))}
          </div>
        </div>
      )}

      {/* Disclaimer */}
      <p className="text-[11px] text-gray-600 text-center">{result.disclaimer}</p>

      {/* Processing time */}
      <p className="text-[10px] text-gray-700 text-center font-mono">
        Processed in {result.processing_ms.toFixed(0)}ms
      </p>
    </motion.div>
  );
}

function ProfileRow({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <span className="text-xs text-gray-500">{label}</span>
      <p className="text-sm text-gray-200">{value}</p>
    </div>
  );
}
