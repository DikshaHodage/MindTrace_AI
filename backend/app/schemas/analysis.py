from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

MAX_TEXT_CHARS = 10_000


class AnalyzeRequest(BaseModel):
    text: str = Field(..., description="Message to analyze", max_length=MAX_TEXT_CHARS)
    store: bool = Field(True, description="Save a summary of this analysis to history")


class FeedbackRequest(BaseModel):
    analysis_id: int = Field(..., description="ID of the analysis to rate")
    rating: str = Field(..., pattern="^(up|down)$", description="Thumbs up or down")
    comment: str = Field("", max_length=1000, description="Optional feedback comment")


class UrlRequest(BaseModel):
    url: str = Field(..., max_length=2048)


class Evidence(BaseModel):
    start: int
    end: int
    text: str
    explanation: str
    weight: float


class TechniqueDetection(BaseModel):
    id: str
    name: str
    category: str
    confidence: float
    rule_score: float
    model_score: Optional[float] = None
    source: str  # "rules", "model", "rules+model"
    description: str
    explanation: str
    evidence: list[Evidence]


class Highlight(BaseModel):
    start: int
    end: int
    text: str
    technique_id: str
    technique: str
    confidence: float
    explanation: str


class EmotionScore(BaseModel):
    emotion: str
    score: float
    expressed: float
    targeted: float


class EmotionResult(BaseModel):
    scores: list[EmotionScore]
    dominant: list[str]
    target_emotion_label: str
    intensity: float
    source: str


class IntentScore(BaseModel):
    intent: str
    label: str
    score: float


class IntentResult(BaseModel):
    primary: str
    label: str
    summary: str
    domain: str
    confidence: float
    candidates: list[IntentScore]
    evidence: list[str]
    source: str


class TargetActionResult(BaseModel):
    action: str
    description: str
    confidence: float
    secondary: list[str]
    evidence: list[str]


class Entity(BaseModel):
    text: str
    label: str
    start: int
    end: int


class LinguisticSignal(BaseModel):
    id: str
    name: str
    value: float
    display: str
    level: str  # none | low | medium | high
    description: str
    evidence: list[str] = []


class UrlAnalysis(BaseModel):
    url: str
    normalized: str
    domain: str
    risk_score: int
    risk_level: str
    indicators: list[dict]
    visited: bool = False
    note: str = "Static analysis only. The URL was never opened or requested."


class RiskComponent(BaseModel):
    id: str
    name: str
    raw: float
    weight: float
    points: float
    reason: str


class RiskResult(BaseModel):
    score: int
    level: str
    meaning: str
    components: list[RiskComponent]
    adjustments: list[dict]


class CommunicationProfile(BaseModel):
    influence_style: str
    emotional_intensity: int
    action_pressure: int
    likely_strategy: str
    target_behavior: str
    tone: str


class TechniqueTip(BaseModel):
    technique: str
    technique_id: str
    tip: str
    do: str
    dont: str


class EmotionGuidance(BaseModel):
    emotion: str
    self_care: str
    response_tip: str


class QuickAction(BaseModel):
    icon: str
    label: str
    description: str


class Recommendations(BaseModel):
    urgency: str
    summary: str
    primary_action: str
    technique_tips: list[TechniqueTip]
    emotion_guidance: list[EmotionGuidance]
    action_warning: str
    action_advice: str
    quick_actions: list[QuickAction]
    safety_score: int


class LanguageInfo(BaseModel):
    code: str
    name: str


class AnalysisResult(BaseModel):
    id: Optional[int] = None
    created_at: Optional[str] = None
    text: str
    char_count: int
    word_count: int
    language: LanguageInfo = LanguageInfo(code="en", name="English")
    risk: RiskResult
    techniques: list[TechniqueDetection]
    highlights: list[Highlight]
    emotion: EmotionResult
    intent: IntentResult
    target_action: TargetActionResult
    entities: list[Entity]
    signals: list[LinguisticSignal]
    urls: list[UrlAnalysis]
    profile: CommunicationProfile
    explanation: str
    recommendations: Recommendations
    disclaimer: str
    engine: dict
    processing_ms: float
