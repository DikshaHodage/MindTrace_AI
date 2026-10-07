import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Search, Activity, Shield, BarChart3, ArrowRight } from "lucide-react";
import { api } from "../services/api";

export default function Dashboard() {
  const [stats, setStats] = useState<Record<string, unknown> | null>(null);
  const [health, setHealth] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    api.stats().then(setStats).catch(() => {});
    api.health().then(setHealth).catch(() => {});
  }, []);

  const total = (stats?.total_analyses as number) ?? 0;
  const avgRisk = (stats?.avg_risk_score as number) ?? 0;

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      <div>
        <motion.h1
          initial={{ opacity: 0, y: -12 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-3xl font-extrabold text-white tracking-tight"
        >
          MINDTRACE AI
        </motion.h1>
        <p className="text-gray-400 mt-1">
          Read between the lines. Understand the influence.
        </p>
      </div>

      {/* Quick action */}
      <Link
        to="/analyze"
        className="glass-card-hover p-6 flex items-center gap-4 group block"
      >
        <div className="p-3 rounded-xl bg-accent/10">
          <Search size={24} className="text-accent" />
        </div>
        <div className="flex-1">
          <h2 className="font-semibold text-white group-hover:text-accent transition-colors">
            Analyze a Message
          </h2>
          <p className="text-sm text-gray-400 mt-0.5">
            Paste any text to detect manipulation, intent, emotion, and risk.
          </p>
        </div>
        <ArrowRight size={20} className="text-gray-600 group-hover:text-accent transition-colors" />
      </Link>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {[
          {
            icon: Activity,
            label: "Analyses Run",
            value: total,
            color: "text-accent",
          },
          {
            icon: Shield,
            label: "Avg Risk Score",
            value: total > 0 ? Math.round(avgRisk) : "—",
            color: "text-risk-elevated",
          },
          {
            icon: BarChart3,
            label: "Engine Status",
            value: health ? "Online" : "—",
            color: "text-risk-low",
          },
        ].map((stat, i) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className="glass-card p-5"
          >
            <div className="flex items-center gap-3">
              <stat.icon size={18} className={stat.color} />
              <span className="text-sm text-gray-400">{stat.label}</span>
            </div>
            <p className={`text-2xl font-bold mt-2 ${stat.color}`}>{stat.value}</p>
          </motion.div>
        ))}
      </div>

      {/* Capabilities */}
      <div className="glass-card p-6">
        <h3 className="font-semibold text-white mb-4">Platform Capabilities</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {[
            "Multi-label manipulation detection (15 techniques)",
            "Intent & target action classification",
            "Emotion analysis with expressed vs. targeted distinction",
            "Named entity recognition",
            "Linguistic signal analysis",
            "Static URL risk analysis",
            "Transparent 0–100 risk scoring",
            "Explainable AI with evidence spans",
          ].map((cap) => (
            <div key={cap} className="flex items-start gap-2 text-sm text-gray-300">
              <span className="text-accent mt-0.5">•</span>
              {cap}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
