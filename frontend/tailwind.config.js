/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "Segoe UI", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "Consolas", "monospace"],
      },
      colors: {
        ink: { 950: "#05070d", 900: "#0a0e1a", 850: "#0e1322", 800: "#131a2c", 700: "#1c2540", 600: "#2a3556" },
        accent: { DEFAULT: "#6ee7f9", soft: "#22d3ee", deep: "#0891b2" },
        risk: { low: "#22c55e", moderate: "#eab308", elevated: "#f97316", high: "#ef4444", critical: "#dc2626" },
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(110,231,249,0.15), 0 8px 40px -12px rgba(34,211,238,0.35)",
      },
    },
  },
  plugins: [],
};
