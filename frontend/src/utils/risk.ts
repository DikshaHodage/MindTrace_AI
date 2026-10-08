export function riskColor(level: string): string {
  const map: Record<string, string> = {
    LOW: "text-risk-low",
    MODERATE: "text-risk-moderate",
    ELEVATED: "text-risk-elevated",
    HIGH: "text-risk-high",
    CRITICAL: "text-risk-critical",
  };
  return map[level.toUpperCase()] ?? "text-surface-400";
}

export function riskBg(level: string): string {
  const map: Record<string, string> = {
    LOW: "bg-risk-low",
    MODERATE: "bg-risk-moderate",
    ELEVATED: "bg-risk-elevated",
    HIGH: "bg-risk-high",
    CRITICAL: "bg-risk-critical",
  };
  return map[level.toUpperCase()] ?? "bg-surface-400";
}

export function riskBgSoft(level: string): string {
  const map: Record<string, string> = {
    LOW: "bg-risk-low/10",
    MODERATE: "bg-risk-moderate/10",
    ELEVATED: "bg-risk-elevated/10",
    HIGH: "bg-risk-high/10",
    CRITICAL: "bg-risk-critical/10",
  };
  return map[level.toUpperCase()] ?? "bg-surface-400/10";
}

export function riskBorder(level: string): string {
  const map: Record<string, string> = {
    LOW: "border-risk-low/20",
    MODERATE: "border-risk-moderate/20",
    ELEVATED: "border-risk-elevated/20",
    HIGH: "border-risk-high/20",
    CRITICAL: "border-risk-critical/20",
  };
  return map[level.toUpperCase()] ?? "border-surface-400/20";
}

export function riskHex(level: string): string {
  const map: Record<string, string> = {
    LOW: "#10b981",
    MODERATE: "#f59e0b",
    ELEVATED: "#f97316",
    HIGH: "#ef4444",
    CRITICAL: "#dc2626",
  };
  return map[level.toUpperCase()] ?? "#94a3b8";
}
