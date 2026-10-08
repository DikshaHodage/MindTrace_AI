import { motion } from "framer-motion";
import {
  ShieldAlert,
  ShieldCheck,
  Shield,
  CheckCircle2,
  XCircle,
  Lightbulb,
  Heart,
  ChevronDown,
  ChevronUp,
  Phone,
  Flag,
  Lock,
  Link as LinkIcon,
  Users,
  AlertTriangle,
} from "lucide-react";
import { useState } from "react";
import type { Recommendations } from "../types/analysis";

const ICON_MAP: Record<string, typeof ShieldAlert> = {
  "shield-alert": ShieldAlert,
  "flag": Flag,
  "phone": Phone,
  "lock": Lock,
  "link": LinkIcon,
  "heart": Heart,
  "check-circle": CheckCircle2,
  "users": Users,
};

function urgencyColor(urgency: string) {
  switch (urgency) {
    case "critical": return "text-risk-critical bg-red-50 dark:bg-red-500/10 border-red-200 dark:border-red-500/20";
    case "high": return "text-risk-high bg-red-50 dark:bg-red-500/10 border-red-200 dark:border-red-500/20";
    case "moderate": return "text-risk-elevated bg-orange-50 dark:bg-orange-500/10 border-orange-200 dark:border-orange-500/20";
    case "low": return "text-risk-moderate bg-amber-50 dark:bg-amber-500/10 border-amber-200 dark:border-amber-500/20";
    default: return "text-mint bg-emerald-50 dark:bg-emerald-500/10 border-emerald-200 dark:border-emerald-500/20";
  }
}

export default function RecommendationPanel({ rec }: { rec: Recommendations }) {
  const [expandedTip, setExpandedTip] = useState<number | null>(null);

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-5"
    >
      {/* Header + Safety Score */}
      <div className="card p-6">
        <div className="flex items-start justify-between gap-4 flex-wrap">
          <div className="flex-1">
            <h3 className="section-title mb-3">
              <Lightbulb size={15} className="text-brand" /> Recommended Actions
            </h3>
            <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-xl border text-xs font-semibold ${urgencyColor(rec.urgency)}`}>
              {rec.urgency === "critical" || rec.urgency === "high" ? <ShieldAlert size={14} /> : rec.urgency === "minimal" ? <ShieldCheck size={14} /> : <Shield size={14} />}
              {rec.urgency.toUpperCase()} PRIORITY
            </div>
            <p className="text-sm text-surface-600 mt-3 leading-relaxed">{rec.summary}</p>
            <p className="text-sm text-surface-800 font-medium mt-2">{rec.primary_action}</p>
          </div>
          <div className="flex flex-col items-center gap-1">
            <div className="relative w-16 h-16">
              <svg viewBox="0 0 36 36" className="w-16 h-16 -rotate-90">
                <path d="M18 2.5 a 15.5 15.5 0 0 1 0 31 a 15.5 15.5 0 0 1 0 -31" fill="none" className="stroke-surface-200" strokeWidth="3" />
                <path
                  d="M18 2.5 a 15.5 15.5 0 0 1 0 31 a 15.5 15.5 0 0 1 0 -31"
                  fill="none"
                  className={`stroke-current ${rec.safety_score >= 60 ? "text-mint" : rec.safety_score >= 30 ? "text-amber-500" : "text-risk-high"}`}
                  strokeWidth="3"
                  strokeLinecap="round"
                  strokeDasharray={`${rec.safety_score * 0.974} 100`}
                />
              </svg>
              <span className="absolute inset-0 flex items-center justify-center text-sm font-bold text-surface-800">{rec.safety_score}</span>
            </div>
            <span className="text-[10px] text-surface-400 font-medium">SAFETY</span>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      {rec.quick_actions.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {rec.quick_actions.map((qa, i) => {
            const Icon = ICON_MAP[qa.icon] || AlertTriangle;
            return (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className="card p-4 flex items-start gap-3"
              >
                <div className="w-8 h-8 rounded-lg bg-brand-50 dark:bg-brand/10 flex items-center justify-center shrink-0">
                  <Icon size={15} className="text-brand" />
                </div>
                <div>
                  <p className="text-sm font-semibold text-surface-800">{qa.label}</p>
                  <p className="text-xs text-surface-500 mt-0.5 leading-relaxed">{qa.description}</p>
                </div>
              </motion.div>
            );
          })}
        </div>
      )}

      {/* Action Warning */}
      {rec.action_warning && (
        <div className="card p-5 border-l-4 border-l-brand">
          <p className="text-sm font-semibold text-surface-800">{rec.action_warning}</p>
          <p className="text-xs text-surface-500 mt-1.5 leading-relaxed">{rec.action_advice}</p>
        </div>
      )}

      {/* Technique-Specific Tips */}
      {rec.technique_tips.length > 0 && (
        <div className="card p-6 space-y-3">
          <h4 className="text-xs font-semibold text-surface-400 uppercase tracking-wider">How to Handle Each Technique</h4>
          {rec.technique_tips.map((tip, i) => (
            <div key={tip.technique_id} className="bg-surface-100 dark:bg-surface-200 rounded-xl overflow-hidden">
              <button
                onClick={() => setExpandedTip(expandedTip === i ? null : i)}
                className="w-full text-left px-4 py-3 flex items-center justify-between hover:bg-surface-200 dark:hover:bg-surface-300 transition-colors"
              >
                <span className="text-sm font-medium text-surface-800">{tip.technique}</span>
                {expandedTip === i ? <ChevronUp size={14} className="text-surface-400" /> : <ChevronDown size={14} className="text-surface-400" />}
              </button>
              {expandedTip === i && (
                <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="px-4 pb-4 space-y-2">
                  <p className="text-xs text-surface-500 leading-relaxed">{tip.tip}</p>
                  <div className="flex items-start gap-2">
                    <CheckCircle2 size={13} className="text-mint shrink-0 mt-0.5" />
                    <p className="text-xs text-surface-600"><span className="font-semibold text-mint">Do:</span> {tip.do}</p>
                  </div>
                  <div className="flex items-start gap-2">
                    <XCircle size={13} className="text-risk-high shrink-0 mt-0.5" />
                    <p className="text-xs text-surface-600"><span className="font-semibold text-risk-high">Don't:</span> {tip.dont}</p>
                  </div>
                </motion.div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Emotional Guidance */}
      {rec.emotion_guidance.length > 0 && (
        <div className="card p-6 space-y-3">
          <h4 className="text-xs font-semibold text-surface-400 uppercase tracking-wider flex items-center gap-1.5">
            <Heart size={12} /> Emotional Well-being
          </h4>
          {rec.emotion_guidance.map((eg) => (
            <div key={eg.emotion} className="bg-surface-100 dark:bg-surface-200 rounded-xl p-4 space-y-2">
              <span className="text-[10px] font-mono text-brand/60 bg-brand-50 dark:bg-brand/10 px-2 py-0.5 rounded-full">{eg.emotion}</span>
              <p className="text-xs text-surface-500 leading-relaxed">{eg.self_care}</p>
              <p className="text-xs text-surface-600 leading-relaxed font-medium">{eg.response_tip}</p>
            </div>
          ))}
        </div>
      )}
    </motion.div>
  );
}
