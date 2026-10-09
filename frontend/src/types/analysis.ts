export interface Evidence {
  start: number;
  end: number;
  text: string;
  explanation: string;
  weight: number;
}

export interface TechniqueDetection {
  id: string;
  name: string;
  category: string;
  confidence: number;
  rule_score: number;
  model_score: number | null;
  source: string;
  description: string;
  explanation: string;
  evidence: Evidence[];
}

export interface Highlight {
  start: number;
  end: number;
  text: string;
  technique_id: string;
  technique: string;
  confidence: number;
  explanation: string;
}

export interface EmotionScore {
  emotion: string;
  score: number;
  expressed: number;
  targeted: number;
}

export interface EmotionResult {
  scores: EmotionScore[];
  dominant: string[];
  target_emotion_label: string;
  intensity: number;
  source: string;
}

export interface IntentScore {
  intent: string;
  label: string;
  score: number;
}

export interface IntentResult {
  primary: string;
  label: string;
  summary: string;
  domain: string;
  confidence: number;
  candidates: IntentScore[];
  evidence: string[];
  source: string;
}

export interface TargetActionResult {
  action: string;
  description: string;
  confidence: number;
  secondary: string[];
  evidence: string[];
}

export interface Entity {
  text: string;
  label: string;
  start: number;
  end: number;
}

export interface LinguisticSignal {
  id: string;
  name: string;
  value: number;
  display: string;
  level: string;
  description: string;
  evidence: string[];
}

export interface UrlAnalysis {
  url: string;
  normalized: string;
  domain: string;
  risk_score: number;
  risk_level: string;
  indicators: Record<string, unknown>[];
  visited: boolean;
  note: string;
}

export interface RiskComponent {
  id: string;
  name: string;
  raw: number;
  weight: number;
  points: number;
  reason: string;
}

export interface RiskResult {
  score: number;
  level: string;
  meaning: string;
  components: RiskComponent[];
  adjustments: Record<string, unknown>[];
}

export interface CommunicationProfile {
  influence_style: string;
  emotional_intensity: number;
  action_pressure: number;
  likely_strategy: string;
  target_behavior: string;
  tone: string;
}

export interface TechniqueTip {
  technique: string;
  technique_id: string;
  tip: string;
  do: string;
  dont: string;
}

export interface EmotionGuidance {
  emotion: string;
  self_care: string;
  response_tip: string;
}

export interface QuickAction {
  icon: string;
  label: string;
  description: string;
}

export interface Recommendations {
  urgency: string;
  summary: string;
  primary_action: string;
  technique_tips: TechniqueTip[];
  emotion_guidance: EmotionGuidance[];
  action_warning: string;
  action_advice: string;
  quick_actions: QuickAction[];
  safety_score: number;
}

export interface LanguageInfo {
  code: string;
  name: string;
}

export interface AnalysisResult {
  id: number | null;
  created_at: string | null;
  text: string;
  char_count: number;
  word_count: number;
  language?: LanguageInfo;
  risk: RiskResult;
  techniques: TechniqueDetection[];
  highlights: Highlight[];
  emotion: EmotionResult;
  intent: IntentResult;
  target_action: TargetActionResult;
  entities: Entity[];
  signals: LinguisticSignal[];
  urls: UrlAnalysis[];
  profile: CommunicationProfile;
  explanation: string;
  recommendations: Recommendations;
  disclaimer: string;
  engine: Record<string, unknown>;
  processing_ms: number;
}

export interface DemoExample {
  id: string;
  title: string;
  category: string;
  text: string;
  expected: string[];
  pitch_step?: number;
}

export interface TechniqueCatalogItem {
  id: string;
  name: string;
  full_name: string;
  category: string;
  severity: number;
  description: string;
  example: string;
  target_emotions: string[];
  pattern_count: number;
}

export interface HistoryItem {
  id: number;
  created_at: string;
  preview: string;
  risk_score: number;
  risk_level: string;
  techniques: string[];
  intent: string;
  target_action: string;
}

export type RiskLevel = "LOW" | "MODERATE" | "ELEVATED" | "HIGH" | "CRITICAL";
