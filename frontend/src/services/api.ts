import type { AnalysisResult, DemoExample, HistoryItem, TechniqueCatalogItem, UrlAnalysis } from "../types/analysis";

const BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, opts?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...opts,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed (${res.status})`);
  }
  return res.json();
}

export const api = {
  health: () => request<Record<string, unknown>>("/api/health"),

  analyze: (text: string) =>
    request<AnalysisResult>("/api/analyze", {
      method: "POST",
      body: JSON.stringify({ text, store: true }),
    }),

  analyzeUrl: (url: string) =>
    request<UrlAnalysis>("/api/analyze-url", {
      method: "POST",
      body: JSON.stringify({ url }),
    }),

  examples: () => request<DemoExample[]>("/api/examples"),

  techniques: () => request<TechniqueCatalogItem[]>("/api/techniques"),

  history: (params?: { limit?: number; offset?: number; search?: string; level?: string }) => {
    const q = new URLSearchParams();
    if (params?.limit) q.set("limit", String(params.limit));
    if (params?.offset) q.set("offset", String(params.offset));
    if (params?.search) q.set("search", params.search);
    if (params?.level) q.set("level", params.level);
    return request<{ items: HistoryItem[]; total: number }>(`/api/history?${q}`);
  },

  historyItem: (id: number) => request<AnalysisResult>(`/api/history/${id}`),

  deleteHistory: (id: number) =>
    request<{ deleted: number }>(`/api/history/${id}`, { method: "DELETE" }),

  clearHistory: () => request<{ deleted: number }>("/api/history", { method: "DELETE" }),

  stats: () => request<Record<string, unknown>>("/api/stats"),

  submitFeedback: (analysisId: number, rating: "up" | "down", comment?: string) =>
    request<{ id: number; analysis_id: number; rating: string }>("/api/feedback", {
      method: "POST",
      body: JSON.stringify({ analysis_id: analysisId, rating, comment: comment ?? "" }),
    }),

  getFeedback: (analysisId: number) =>
    request<{ rating: string | null; comment: string; created_at: string | null }>(`/api/feedback/${analysisId}`),
};
