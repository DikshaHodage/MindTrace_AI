import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ThumbsUp, ThumbsDown, Send, CheckCircle2 } from "lucide-react";
import { api } from "../services/api";

interface Props {
  analysisId: number | null;
}

export default function FeedbackWidget({ analysisId }: Props) {
  const [rating, setRating] = useState<"up" | "down" | null>(null);
  const [comment, setComment] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [showComment, setShowComment] = useState(false);

  if (!analysisId || submitted) {
    return submitted ? (
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="card p-4 flex items-center justify-center gap-2 text-sm text-mint"
      >
        <CheckCircle2 size={16} />
        Thanks for your feedback! This helps improve MindTrace.
      </motion.div>
    ) : null;
  }

  const handleSubmit = async (r: "up" | "down") => {
    setRating(r);
    if (r === "down") {
      setShowComment(true);
      return;
    }
    try {
      await api.submitFeedback(analysisId, r);
      setSubmitted(true);
    } catch { /* ignore */ }
  };

  const sendWithComment = async () => {
    if (!rating) return;
    try {
      await api.submitFeedback(analysisId, rating, comment);
      setSubmitted(true);
    } catch { /* ignore */ }
  };

  return (
    <div className="card p-5 space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-sm text-surface-600">Was this analysis helpful?</p>
        <div className="flex items-center gap-2">
          <button
            onClick={() => handleSubmit("up")}
            className={`p-2.5 rounded-xl transition-all ${
              rating === "up"
                ? "bg-mint/10 text-mint"
                : "hover:bg-surface-100 dark:hover:bg-surface-200 text-surface-400 hover:text-mint"
            }`}
          >
            <ThumbsUp size={18} />
          </button>
          <button
            onClick={() => handleSubmit("down")}
            className={`p-2.5 rounded-xl transition-all ${
              rating === "down"
                ? "bg-risk-high/10 text-risk-high"
                : "hover:bg-surface-100 dark:hover:bg-surface-200 text-surface-400 hover:text-risk-high"
            }`}
          >
            <ThumbsDown size={18} />
          </button>
        </div>
      </div>

      <AnimatePresence>
        {showComment && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="space-y-2"
          >
            <textarea
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              placeholder="What could be improved? (optional)"
              rows={2}
              className="w-full bg-surface-100 dark:bg-surface-200 rounded-xl border border-surface-200 focus:border-brand focus:ring-2 focus:ring-brand/20 outline-none px-3 py-2 text-sm text-surface-800 placeholder:text-surface-400 resize-none"
            />
            <button
              onClick={sendWithComment}
              className="btn-primary text-xs flex items-center gap-1.5"
            >
              <Send size={12} /> Submit Feedback
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
