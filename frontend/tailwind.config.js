/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "Segoe UI", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "Consolas", "monospace"],
      },
      colors: {
        surface: {
          50: "var(--surface-50)",
          100: "var(--surface-100)",
          200: "var(--surface-200)",
          300: "var(--surface-300)",
          400: "var(--surface-400)",
          500: "var(--surface-500)",
          600: "var(--surface-600)",
          700: "var(--surface-700)",
          800: "var(--surface-800)",
          900: "var(--surface-900)",
        },
        brand: {
          DEFAULT: "#6366f1",
          light: "#818cf8",
          dark: "#4f46e5",
          50: "#eef2ff",
          100: "#e0e7ff",
          500: "#6366f1",
          600: "#4f46e5",
          700: "#4338ca",
        },
        coral: {
          DEFAULT: "#ff6154",
          light: "#ff8a7a",
          dark: "#e5453a",
        },
        mint: {
          DEFAULT: "#10b981",
          light: "#34d399",
        },
        risk: {
          low: "#10b981",
          moderate: "#f59e0b",
          elevated: "#f97316",
          high: "#ef4444",
          critical: "#dc2626",
        },
      },
      boxShadow: {
        "card-light": "0 1px 3px rgba(0,0,0,0.04), 0 4px 16px rgba(0,0,0,0.06)",
        "card-light-hover": "0 4px 24px rgba(0,0,0,0.1)",
        "card-dark": "0 2px 8px rgba(0,0,0,0.3), 0 0 0 1px rgba(255,255,255,0.04)",
        "card-dark-hover": "0 8px 32px rgba(0,0,0,0.4), 0 0 0 1px rgba(255,255,255,0.06)",
        "brand-glow": "0 4px 24px -4px rgba(99,102,241,0.4)",
      },
    },
  },
  plugins: [],
};
