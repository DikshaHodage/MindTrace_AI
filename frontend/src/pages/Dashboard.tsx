import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Search,
  Activity,
  Shield,
  Zap,
  ArrowRight,

  Sparkles,
  Target,
  Eye,
  Lock,
  FileSearch,
  CheckCircle2,
} from "lucide-react";
import { api } from "../services/api";

const fadeUp = (delay = 0) => ({
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.5, delay },
});

export default function Dashboard() {
  const [stats, setStats] = useState<Record<string, unknown> | null>(null);
  const [health, setHealth] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    api.stats().then(setStats).catch(() => {});
    api.health().then(setHealth).catch(() => {});
  }, []);

  const total = (stats?.total as number) ?? 0;
  const avgRisk = (stats?.average_risk as number) ?? 0;
  const highRisk = (stats?.high_risk as number) ?? 0;
  const fb = (stats?.feedback as Record<string, number>) ?? {};
  const fbTotal = fb.total ?? 0;

  return (
    <div className="space-y-12">
      {/* Hero */}
      <motion.div {...fadeUp()} className="relative overflow-hidden rounded-3xl">
        <div className="absolute inset-0 bg-gradient-to-br from-brand via-brand-dark to-indigo-900" />
        <div className="absolute inset-0 opacity-[0.15]" style={{ backgroundImage: "radial-gradient(circle at 20% 50%, rgba(255,255,255,0.3), transparent 50%), radial-gradient(circle at 80% 20%, rgba(255,255,255,0.2), transparent 40%)" }} />

        <div className="relative px-8 py-12 sm:px-12 sm:py-16">
          <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-8">
            <div className="max-w-xl">
              <div className="inline-flex items-center gap-2 bg-white/10 backdrop-blur-sm text-white/80 text-xs font-medium px-3 py-1.5 rounded-full mb-6">
                <Sparkles size={12} />
                AI-Powered Communication Intelligence
              </div>
              <h1 className="text-4xl sm:text-5xl font-extrabold text-white leading-[1.1] tracking-tight">
                Decode the intent<br />
                behind every message
              </h1>
              <p className="text-indigo-100 mt-4 text-lg leading-relaxed max-w-md">
                Detect manipulation, analyze emotions, and understand the influence strategy in any communication.
              </p>
              <Link
                to="/analyze"
                className="inline-flex items-center gap-2.5 mt-8 bg-white text-brand-dark font-semibold px-7 py-3 rounded-xl hover:bg-indigo-50 transition-all duration-200 shadow-lg hover:shadow-xl active:scale-[0.98]"
              >
                <Search size={18} />
                Analyze a Message
                <ArrowRight size={16} />
              </Link>
            </div>

            {/* Hero stats */}
            <div className="flex flex-col gap-3 w-full lg:w-auto">
              {[
                { value: "15", label: "Detection Techniques", icon: Target },
                { value: "8", label: "Emotion Dimensions", icon: Eye },
                { value: "7", label: "Risk Components", icon: Shield },
              ].map((s, i) => (
                <motion.div
                  key={s.label}
                  initial={{ opacity: 0, x: 30 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.3 + i * 0.12 }}
                  className="flex items-center gap-4 bg-white/10 backdrop-blur-sm rounded-2xl px-5 py-3.5 border border-white/10"
                >
                  <s.icon size={18} className="text-white/70" />
                  <div>
                    <span className="text-2xl font-bold text-white">{s.value}</span>
                    <p className="text-xs text-indigo-200">{s.label}</p>
                  </div>
                </motion.div>
              ))}
            </div>
          </div>
        </div>
      </motion.div>

      {/* Stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-5">
        {[
          { icon: Activity, label: "Total Analyses", value: total, color: "text-brand", bg: "bg-brand-50 dark:bg-brand/10" },
          { icon: Shield, label: "Avg Risk Score", value: total > 0 ? Math.round(avgRisk) : "—", color: "text-risk-elevated", bg: "bg-orange-50 dark:bg-orange-500/10" },
          { icon: Target, label: "High Risk Flagged", value: highRisk, color: "text-risk-high", bg: "bg-red-50 dark:bg-red-500/10" },
          { icon: Zap, label: "User Feedback", value: fbTotal > 0 ? `${Math.round(((fb.up ?? 0) / fbTotal) * 100)}% helpful` : (health ? "Online" : "Offline"), color: fbTotal > 0 ? "text-mint" : (health ? "text-mint" : "text-surface-400"), bg: fbTotal > 0 ? "bg-emerald-50 dark:bg-emerald-500/10" : (health ? "bg-emerald-50 dark:bg-emerald-500/10" : "bg-surface-100") },
        ].map((stat, i) => (
          <motion.div key={stat.label} {...fadeUp(0.15 + i * 0.08)} className="card p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className={`w-10 h-10 rounded-xl ${stat.bg} flex items-center justify-center`}>
                <stat.icon size={18} className={stat.color} />
              </div>
              <span className="text-sm text-surface-500 font-medium">{stat.label}</span>
            </div>
            <p className={`text-3xl font-bold ${stat.color}`}>{stat.value}</p>
          </motion.div>
        ))}
      </div>

      {/* Quick actions */}
      <div>
        <h2 className="text-xl font-bold text-surface-800 mb-5">Get Started</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { to: "/analyze", icon: Search, title: "Analyze Message", desc: "Paste any text to scan", accent: "brand" },
            { to: "/demo", icon: Zap, title: "Live Demo", desc: "Try curated examples", accent: "mint" },
            { to: "/techniques", icon: FileSearch, title: "Technique Library", desc: "Browse 15 techniques", accent: "brand" },
            { to: "/history", icon: Lock, title: "View History", desc: "Past analysis results", accent: "brand" },
          ].map((action, i) => (
            <motion.div key={action.to} {...fadeUp(0.25 + i * 0.06)}>
              <Link to={action.to} className="card-hover p-5 flex flex-col gap-3 group block h-full">
                <div className={`w-10 h-10 rounded-xl flex items-center justify-center transition-transform duration-300 group-hover:scale-110 ${
                  action.accent === "mint" ? "bg-emerald-50 dark:bg-emerald-500/10" : "bg-brand-50 dark:bg-brand/10"
                }`}>
                  <action.icon size={18} className={action.accent === "mint" ? "text-mint" : "text-brand"} />
                </div>
                <div>
                  <h3 className="font-semibold text-surface-800 text-sm group-hover:text-brand transition-colors">{action.title}</h3>
                  <p className="text-xs text-surface-400 mt-0.5">{action.desc}</p>
                </div>
              </Link>
            </motion.div>
          ))}
        </div>
      </div>

      {/* Capabilities */}
      <motion.div {...fadeUp(0.4)} className="card p-8">
        <h3 className="text-xl font-bold text-surface-800 mb-6">Platform Capabilities</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {[
            "Multi-label manipulation detection (15 techniques)",
            "Intent & target action classification",
            "Emotion analysis: expressed vs. targeted",
            "Actionable recommendations with safety score",
            "Human-in-the-loop feedback system",
            "Named entity recognition & linguistic signals",
            "Static URL risk analysis (never opens links)",
            "Transparent 0-100 risk scoring with explainable AI",
          ].map((cap) => (
            <div key={cap} className="flex items-center gap-3 text-sm text-surface-600 py-2">
              <CheckCircle2 size={16} className="text-mint shrink-0" />
              {cap}
            </div>
          ))}
        </div>
      </motion.div>
    </div>
  );
}
