import { motion } from "framer-motion";
import {
  FileText,
  Cpu,
  BarChart3,
  Shield,
  Lightbulb,
  Layers,
  ArrowDown,
} from "lucide-react";

const steps = [
  {
    icon: FileText,
    title: "Text Preprocessing",
    desc: "Input text is cleaned, tokenized, and sentence-split while preserving character offsets for accurate highlighting.",
  },
  {
    icon: Layers,
    title: "Linguistic Signal Detection",
    desc: "Rule-based analysis detects urgency markers, threats, commands, excessive capitalization, repeated phrases, and calls to action.",
  },
  {
    icon: Cpu,
    title: "Semantic / Transformer Analysis",
    desc: "TF-IDF + classical ML baselines classify patterns. Optional pretrained transformers provide deeper semantic understanding.",
  },
  {
    icon: BarChart3,
    title: "Multi-label Classification",
    desc: "Three parallel classifiers detect manipulation techniques (15 types), intent (14 classes), and emotion (8 dimensions).",
  },
  {
    icon: Shield,
    title: "Risk Engine",
    desc: "Seven weighted components produce a transparent 0–100 risk score: manipulation, emotional pressure, urgency, threat, sensitive action, URL indicators, and linguistic pressure.",
  },
  {
    icon: Lightbulb,
    title: "Explainable Report",
    desc: "Exact phrases are highlighted with their associated techniques. A communication profile and natural-language explanation summarize the influence strategy.",
  },
];

export default function HowItWorks() {
  return (
    <div className="max-w-3xl mx-auto space-y-8">
      <div>
        <h1 className="text-2xl font-extrabold text-white tracking-tight">How It Works</h1>
        <p className="text-sm text-gray-400 mt-1">
          MINDTRACE uses a hybrid AI pipeline combining rules, classical ML, and transformers.
        </p>
      </div>

      {/* Pipeline steps */}
      <div className="space-y-1">
        {steps.map((step, i) => (
          <div key={step.title}>
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.1 }}
              className="glass-card p-5 flex items-start gap-4"
            >
              <div className="p-2.5 rounded-xl bg-accent/10 shrink-0">
                <step.icon size={20} className="text-accent" />
              </div>
              <div>
                <h3 className="font-semibold text-white">{step.title}</h3>
                <p className="text-sm text-gray-400 mt-1 leading-relaxed">{step.desc}</p>
              </div>
            </motion.div>
            {i < steps.length - 1 && (
              <div className="flex justify-center py-1">
                <ArrowDown size={16} className="text-ink-600" />
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Hybrid strategy */}
      <div className="glass-card p-6 space-y-4">
        <h3 className="font-semibold text-white">Hybrid AI Strategy</h3>
        <div className="space-y-3">
          {[
            {
              level: "Level 1",
              name: "Rule-based",
              desc: "Regex patterns and keyword lists for fast, reliable detection of urgency, threats, and common manipulation phrases.",
            },
            {
              level: "Level 2",
              name: "TF-IDF + Classical ML",
              desc: "Logistic regression classifiers trained on labeled data provide a strong baseline for technique and intent classification.",
            },
            {
              level: "Level 3",
              name: "Pretrained Transformers",
              desc: "Hugging Face models for emotion analysis and semantic understanding when available.",
            },
            {
              level: "Level 4",
              name: "Optional LLM",
              desc: "Natural-language explanation layer. Never the sole source of the core verdict.",
            },
          ].map((item) => (
            <div key={item.level} className="flex items-start gap-3">
              <span className="text-xs font-mono text-accent bg-accent/10 px-2 py-1 rounded shrink-0">
                {item.level}
              </span>
              <div>
                <span className="text-sm font-semibold text-white">{item.name}</span>
                <p className="text-xs text-gray-400 mt-0.5">{item.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
