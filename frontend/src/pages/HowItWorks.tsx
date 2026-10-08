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
    color: "bg-blue-50 dark:bg-blue-500/10 text-blue-600 dark:text-blue-400",
  },
  {
    icon: Layers,
    title: "Linguistic Signal Detection",
    desc: "Rule-based analysis detects urgency markers, threats, commands, excessive capitalization, repeated phrases, and calls to action.",
    color: "bg-indigo-50 dark:bg-indigo-500/10 text-indigo-600 dark:text-indigo-400",
  },
  {
    icon: Cpu,
    title: "Semantic / Transformer Analysis",
    desc: "TF-IDF + classical ML baselines classify patterns. Optional pretrained transformers provide deeper semantic understanding.",
    color: "bg-brand-50 dark:bg-brand/10 text-brand dark:text-brand-light",
  },
  {
    icon: BarChart3,
    title: "Multi-label Classification",
    desc: "Three parallel classifiers detect manipulation techniques (15 types), intent (14 classes), and emotion (8 dimensions).",
    color: "bg-emerald-50 dark:bg-emerald-500/10 text-emerald-600 dark:text-emerald-400",
  },
  {
    icon: Shield,
    title: "Risk Engine",
    desc: "Seven weighted components produce a transparent 0-100 risk score: manipulation, emotional pressure, urgency, threat, sensitive action, URL indicators, and linguistic pressure.",
    color: "bg-orange-50 dark:bg-orange-500/10 text-orange-600 dark:text-orange-400",
  },
  {
    icon: Lightbulb,
    title: "Explainable Report",
    desc: "Exact phrases are highlighted with their associated techniques. A communication profile and natural-language explanation summarize the influence strategy.",
    color: "bg-amber-50 dark:bg-amber-500/10 text-amber-600 dark:text-amber-400",
  },
];

export default function HowItWorks() {
  return (
    <div className="max-w-4xl mx-auto space-y-10">
      <motion.div
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-3xl font-extrabold text-surface-900 tracking-tight">How It Works</h1>
        <p className="text-surface-500 mt-2">
          MINDTRACE uses a hybrid AI pipeline combining rules, classical ML, and transformers.
        </p>
      </motion.div>

      <div className="space-y-2">
        {steps.map((step, i) => (
          <div key={step.title}>
            <motion.div
              initial={{ opacity: 0, x: -24 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.1 }}
              className="card p-6 flex items-start gap-5"
            >
              <div className={`p-3 rounded-2xl shrink-0 ${step.color}`}>
                <step.icon size={22} />
              </div>
              <div className="flex-1">
                <div className="flex items-center gap-3">
                  <span className="text-[10px] font-mono text-brand/60 bg-brand-50 dark:bg-brand/10 px-2 py-0.5 rounded-full">Step {i + 1}</span>
                  <h3 className="font-semibold text-surface-800 text-base">{step.title}</h3>
                </div>
                <p className="text-sm text-surface-500 mt-2 leading-relaxed">{step.desc}</p>
              </div>
            </motion.div>
            {i < steps.length - 1 && (
              <div className="flex justify-center py-1">
                <ArrowDown size={16} className="text-surface-300" />
              </div>
            )}
          </div>
        ))}
      </div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.6 }}
        className="card p-8 space-y-6 relative overflow-hidden"
      >
        <div className="absolute top-0 right-0 w-[250px] h-[250px] bg-brand/5 rounded-full blur-[80px]" />
        <h3 className="font-bold text-surface-900 text-xl relative z-10">Hybrid AI Strategy</h3>
        <div className="space-y-4 relative z-10">
          {[
            {
              level: "Level 1",
              name: "Rule-based",
              desc: "Regex patterns and keyword lists for fast, reliable detection of urgency, threats, and common manipulation phrases.",
              color: "from-blue-500 to-blue-600",
            },
            {
              level: "Level 2",
              name: "TF-IDF + Classical ML",
              desc: "Logistic regression classifiers trained on labeled data provide a strong baseline for technique and intent classification.",
              color: "from-brand-dark to-brand",
            },
            {
              level: "Level 3",
              name: "Pretrained Transformers",
              desc: "Hugging Face models for emotion analysis and semantic understanding when available.",
              color: "from-mint to-emerald-400",
            },
            {
              level: "Level 4",
              name: "Optional LLM",
              desc: "Natural-language explanation layer. Never the sole source of the core verdict.",
              color: "from-amber-500 to-orange-400",
            },
          ].map((item) => (
            <div key={item.level} className="flex items-start gap-4">
              <span className={`text-xs font-mono text-white bg-gradient-to-r ${item.color} px-3 py-1.5 rounded-xl shrink-0 font-semibold shadow-lg`}>
                {item.level}
              </span>
              <div>
                <span className="text-sm font-semibold text-surface-800">{item.name}</span>
                <p className="text-xs text-surface-500 mt-1 leading-relaxed">{item.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </motion.div>
    </div>
  );
}
